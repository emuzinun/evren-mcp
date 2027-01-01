import anyio
from mcp.client import Client

from evren_mcp.server import build_server
from tests.fakes import envelope

READ_TOOLS = {
    "diagnostics",
    "list_datasets",
    "search_universe",
    "get_credits",
    "get_daily_spend",
    "get_standing",
}


def run(coro):
    return anyio.run(coro)


def test_read_tools_listed_and_marked_read_only(fake, platform, fast_settings):
    srv = build_server(fast_settings, platform=platform)

    async def go():
        async with Client(srv) as c:
            return (await c.list_tools()).tools

    tools = {t.name: t for t in run(go)}
    assert set(tools) >= READ_TOOLS
    assert all(tools[n].annotations.read_only_hint for n in READ_TOOLS)


def test_get_credits_through_mcp(fake, platform, fast_settings):
    fake.on("GET", "/organizations", (200, {"items": [{"credit_balance": "12.5"}]}))
    fake.on("GET", "/billing/ledger", (200, {"items": []}))
    srv = build_server(fast_settings, platform=platform)

    async def go():
        async with Client(srv) as c:
            return await c.call_tool("get_credits", {})

    r = run(go)
    assert not r.is_error and '"bakiye_cr": 12.5' in r.content[0].text


def test_evren_error_message_reaches_client_in_turkish(fake, platform, fast_settings):
    fake.on("GET", "/projects", (200, envelope([])))
    fake.on("GET", "/universe/search", (500, {"success": False}))
    srv = build_server(fast_settings, platform=platform)

    async def go():
        async with Client(srv) as c:
            return await c.call_tool("search_universe", {"query": "drone"})

    r = run(go)
    assert r.is_error and "denemede yanıt vermedi" in r.content[0].text


def test_diagnostics_masks_key(fake, platform, fast_settings):
    srv = build_server(fast_settings, platform=platform)

    async def go():
        async with Client(srv) as c:
            return await c.call_tool("diagnostics", {})

    text = run(go).content[0].text
    assert fast_settings.api_key not in text and "1234" in text  # "…" JSON'da kaçışlanabilir


def test_training_tools_registered_and_spending_ones_not_read_only(fake, platform, fast_settings):
    srv = build_server(fast_settings, platform=platform)

    async def go():
        async with Client(srv) as c:
            return {t.name: t for t in (await c.list_tools()).tools}

    tools = run(go)
    for n in ("estimate_training", "get_training", "list_trainings"):
        assert tools[n].annotations.read_only_hint
    for n in ("start_training", "stop_training"):
        assert tools[n].annotations.read_only_hint is False


def test_start_training_without_quote_is_refused(fake, platform, fast_settings):
    srv = build_server(fast_settings, platform=platform)

    async def go():
        async with Client(srv) as c:
            return await c.call_tool("start_training", {"quote_id": "T-YOK"})

    r = run(go)
    assert r.is_error and "Teklif bulunamadı" in r.content[0].text
    assert fake.calls("POST", "/training/jobs") == []


def test_prompts_and_resources(fake, platform, fast_settings):
    fake.on(
        "GET",
        "/billing/earning/overview",
        (200, envelope({"rules": [{"slug": "daily-login", "cr_reward": 10}]})),
    )
    srv = build_server(fast_settings, platform=platform)

    async def go():
        async with Client(srv) as c:
            prompts = {p.name for p in (await c.list_prompts()).prompts}
            egit = (await c.get_prompt("egit", {"istek": "drone seti"})).messages[0].content.text
            kurallar = (await c.read_resource("evren://kurallar")).contents[0].text
            gunluk = (await c.read_resource("evren://gunluk")).contents[0].text
            return prompts, egit, kurallar, gunluk

    prompts, egit, kurallar, gunluk = run(go)
    assert {"egit", "durum"} <= prompts
    assert "estimate_training" in egit and "drone seti" in egit and "onay" in egit
    assert "daily-login" in kurallar
    assert gunluk == "[]"


def test_stop_is_destructive_and_zip_check_is_separate_from_upload(fake, platform, fast_settings):
    """Ertelenen bulgular: durdurma geri alınamaz; kuru kontrole verilen kalıcı izin gerçek
    yüklemeyi kapsamamalı (Claude Code izni araç adına göre hatırlar)."""
    srv = build_server(fast_settings, platform=platform)

    async def go():
        async with Client(srv) as c:
            return {t.name: t for t in (await c.list_tools()).tools}

    tools = run(go)
    assert tools["stop_training"].annotations.destructive_hint is True
    assert tools["check_dataset_zip"].annotations.read_only_hint is True
    assert tools["upload_dataset"].annotations.read_only_hint is False
    assert "dry_run" not in tools["upload_dataset"].input_schema["properties"]


def test_check_dataset_zip_sends_nothing_to_platform(fake, platform, fast_settings, tmp_path):
    import zipfile

    z = tmp_path / "a.zip"
    with zipfile.ZipFile(z, "w") as f:
        f.writestr("data.yaml", "names: {0: car}\n")
        f.writestr("images/a.jpg", b"A")
    srv = build_server(fast_settings, platform=platform)

    async def go():
        async with Client(srv) as c:
            return await c.call_tool("check_dataset_zip", {"zip_path": str(z)})

    r = run(go)
    assert not r.is_error and '"gorsel": 1' in r.content[0].text
    assert fake.requests == []


def test_daily_spend_reads_the_full_day_without_a_quote(fake, platform, fast_settings, monkeypatch):
    import json
    from datetime import UTC, datetime

    from evren_mcp import account

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2026, 12, 10, 15, tzinfo=UTC)

    monkeypatch.setattr(account, "datetime", Clock)
    rows = [
        {
            "created_at": "2026-12-10T12:00:00Z",
            "amount": "1.0",
            "tx_type": "RELEASE",
            "reference_id": "00000000-0000-4000-8000-000000000041",
        },
        {"created_at": "2026-12-10T10:00:00Z", "amount": "3", "tx_type": "REWARD"},
        {
            "created_at": "2026-12-10T00:00:00Z",
            "amount": "-4.25",
            "tx_type": "HOLD",
            "reference_id": "00000000-0000-4000-8000-000000000041",
        },
        {"created_at": "2026-12-09T23:59:59Z", "amount": "-9.0", "tx_type": "HOLD"},
    ]
    fake.on("GET", "/billing/ledger", (200, {"items": rows[:2]}), (200, {"items": rows[2:]}))
    srv = build_server(fast_settings, platform=platform)

    async def go():
        async with Client(srv) as c:
            return await c.call_tool("get_daily_spend", {})

    result = run(go)
    assert not result.is_error
    assert platform.ledger_cache == {}
    assert json.loads(result.content[0].text) == {
        "gun_utc": "2026-12-10",
        "bugun_harcanan_cr": 3.25,
        "tavan_cr": fast_settings.max_daily_cr,
    }
    assert [(r.method, r.url.path.split("/")[-1], r.url.params["offset"]) for r in fake.requests] == [
        ("GET", "ledger", "0"),
        ("GET", "ledger", "2"),
    ]


def test_daily_spend_does_not_report_an_incomplete_ledger_as_zero(fake, platform, fast_settings):
    fake.on("GET", "/billing/ledger", (200, {"items": [], "total": 3}))
    srv = build_server(fast_settings, platform=platform)

    async def go():
        async with Client(srv) as c:
            return await c.call_tool("get_daily_spend", {})

    result = run(go)
    assert result.is_error and "eksik" in result.content[0].text
