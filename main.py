# uvicorn main:app --reload
from defs import *
from fastapi import FastAPI, Depends, APIRouter, HTTPException
import asyncio
from contextlib import asynccontextmanager

main = prosess()

@asynccontextmanager
async def setting(app: FastAPI):
    await main.writeread_file("r")
    main.mk_gl()
    yield
    await main.writeread_file("w")

app = FastAPI(lifespan=setting)
router = APIRouter(
    prefix="/data",
    dependencies=[Depends(check)]
)
route = {"get_gl": main.get_glaph, "mk_gl": main.glp,"add": main.add, "del": main.remov, "alld": main.alld, "getall": main.get_all, "reload": main.reset_all}
app.include_router(router)



@app.get("/ping")
def ping():
    main.log.debug("@/ping/ : GET_REQEST(ping)")
    if main.run_task:
        return "HELO"
    else:
        return "SERVER_INITNAL_STOP"

@router.post("")           # ~data/
async def posts(request: datas, back: BackgroundTasks, req: Request):
    """
    ## 停止コード
    **001** : task_runが偽のため終了<br>
    **002** : リクエストが不正のため終了
    """
    client_ip = req.state.client_ip
    main.log.debug(f"@/data/ : POST_REQEST(from:{client_ip},{request.tofrom.split(">")[0]})")
    main.req = request
    if main.run_task != True:
        main.log.warning("@/data/ : REQEST_QUITED(001)")
        return main.standard_num("SERVER_STOPPED", {})
    if str(request.types) not in route:
        main.log.error(f"@/data/ : REQEST_QUITED(002)")
        raise HTTPException(status_code=404, detail=main.standard_num("COMMAND_FALSE", {}))
    rt = await route[str(request.types)](back)
    main.log.debug(f"@/data/ : REQEST_FINISHED(from:{client_ip})")
    return rt
