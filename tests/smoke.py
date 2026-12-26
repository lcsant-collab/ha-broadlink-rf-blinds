import asyncio,os,sys
sys.path.insert(0,"/work")
from homeassistant.core import HomeAssistant
from homeassistant import loader,setup
from homeassistant.helpers import entity_registry as er
from homeassistant.exceptions import HomeAssistantError
DOMAIN="broadlink_rf_blinds"
async def main():
    h=HomeAssistant("/work")
    loader.async_setup(h)
    from homeassistant import bootstrap
    await bootstrap.async_from_config_dict({},h)
    await h.async_start()
    assert await setup.async_setup_component(h,"remote",{})
    r=er.async_get(h).async_get_or_create("remote","broadlink","mock",suggested_object_id="demo")
    h.states.async_set(r.entity_id,"on")
    calls=[]
    async def send(call):
        calls.append(call.data["command"][0])
        if fail:raise HomeAssistantError("mock")
    fail=False
    h.services.async_register("remote","send_command",send)
    data=dict(name="Demo",remote=r.entity_id,device="demo",up="up",down="down",stop="stop",rise=1.,fall=1.,delay=0.)
    flow=await h.config_entries.flow.async_init(DOMAIN,context={"source":"user"})
    print(flow["type"])
    res=await h.config_entries.flow.async_configure(flow["flow_id"],data)
    print(res["type"],res.get("errors"))
    await h.async_block_till_done()
    entry=res["result"]
    print(entry.state)
    b=entry.runtime_data
    assert h.states.get(b.entity_id)
    try:await b.async_set_cover_position(position=50)
    except HomeAssistantError:pass
    assert not calls
    form=await h.config_entries.flow.async_init(DOMAIN,context={"source":"user"})
    dup=await h.config_entries.flow.async_configure(form["flow_id"],data)
    assert dup["errors"]["base"]=="duplicate"
    buttons=h.states.async_entity_ids("button")
    assert len(buttons)==2,buttons
    h.states.async_set(r.entity_id,"off")
    try:await b.async_open_cover()
    except HomeAssistantError:pass
    assert b.fault and not calls
    h.states.async_set(r.entity_id,"on")
    await b.reference(0)
    await b.async_set_cover_position(position=50)
    await asyncio.sleep(.7)
    assert calls==["up","stop"],calls
    await b.async_close_cover()
    await b.async_stop_cover()
    await asyncio.sleep(1.1)
    assert calls==["up","stop","down","stop"] and not b.busy
    fail=True
    try:await b.async_open_cover()
    except HomeAssistantError:pass
    assert b.fault and b.current_cover_position is None
    assert await h.config_entries.async_unload(entry.entry_id)
    form=await h.config_entries.flow.async_init(DOMAIN,context={"source":"user"})
    simple={k:v for k,v in data.items() if k not in ("rise","fall")}
    simple["device"]="sample"
    res=await h.config_entries.flow.async_configure(form["flow_id"],simple)
    await h.async_block_till_done()
    b=res["result"].runtime_data
    assert not b.timed and b.vacation is False
    fail=False
    calls.clear()
    await b.async_open_cover()
    switch=er.async_get(h).async_get_entity_id("switch",DOMAIN,res["result"].entry_id+"_vacation")
    assert switch and h.states.is_state(switch,"off"),switch
    from custom_components.broadlink_rf_blinds.diagnostics import async_get_config_entry_diagnostics
    flags=await async_get_config_entry_diagnostics(h,res["result"])
    assert len(flags)==4 and all(type(v) is bool for v in flags.values())
    await h.services.async_call("switch","turn_on",{"entity_id":switch},blocking=True)
    try:await b.async_close_cover()
    except HomeAssistantError:pass
    await b.async_stop_cover()
    assert calls==["up","stop"] and b.vacation,(calls,b.vacation,switch)
    print("RF PASS",flush=True)
    from homeassistant.components.blueprint.models import Blueprint, BlueprintInputs
    from homeassistant.util.yaml import load_yaml
    from homeassistant.components.automation.config import async_validate_config_item, AUTOMATION_BLUEPRINT_SCHEMA
    bp=Blueprint(load_yaml("/work/blueprints/schedule.yaml"),schema=AUTOMATION_BLUEPRINT_SCHEMA,expected_domain="automation")
    obj=BlueprintInputs(bp,{"use_blueprint":{"path":"schedule.yaml","input":{"blinds":["cover.demo"],"vacation":"input_boolean.away","at_time":"09:00:00","target_percent":50}}})
    obj.validate()
    assert await async_validate_config_item(h,"automation",obj.async_substitute())
    print("PASS")
    await h.async_stop()
asyncio.run(main())
