from fastapi import  HTTPException, Request, BackgroundTasks
from pydantic import BaseModel
import time
import re
import hashlib
import hmac
from nanoid import generate
import aiofiles as afile
from pathlib import Path
def set_logging():
    import logging
    from logging.handlers import RotatingFileHandler
    from pathlib import Path
    logger = logging.getLogger("app")
    logger.setLevel(logging.DEBUG)
    if logger.handlers:
        return logger
    log_dir = Path("logs")
    log_dir.mkdir(parents=True, exist_ok=True)

    formatter = logging.Formatter(
        "%(levelname)s %(asctime)s.%(msecs)03d %(name)s %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    # CLI
    cli_handler = logging.StreamHandler()
    cli_handler.setLevel(logging.DEBUG)
    cli_handler.setFormatter(formatter)
    # FILE
    file_handler = RotatingFileHandler(
        log_dir / "app.log",
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    logger.addHandler(cli_handler)
    logger.addHandler(file_handler)
    logger.propagate = False
    return logger



class datas(BaseModel):
    types: str
    tofrom: str
    data: dict

class prosess:
    def __init__(self):
        from logging import Logger
        self.req: datas = None
        self.log:Logger = set_logging()
        self.run_task: bool = True
        self.glaph: str = ""
        self.people: list[str] = []
        self.reqs: dict[datas] = []

    def standard_num(self, name:str, data:dict):
        retrun_num: datas = {"type": str(name), "tofrom": self.tofr(self.req.tofrom), "data": data}
        return retrun_num

    async def writeread_file(self, mode="w"):
        if not Path("people.pn").is_file() and mode=="r":
            return
        if mode in ["r", "w"]:
            pass
        else:
            self.log.warning("@_prosess/writeread_file : Incorrect internal value")
            mode = "r"
        async with afile.open("people.pn", mode=mode, encoding="utf-8") as f:
            if mode == "w" and self.people:
                await f.write("\n".join(self.people) + "\n")
            elif mode == "r":
                self.people = (await f.read()).splitlines()
        self.log.debug(f"@_prosess/writeread_file : Update values(mode={mode})")

    def mk_gl(self):
        from glaph import plot_hourly
        self.glaph = plot_hourly(self.people)
    
    def tofr(self, tofrom: str):
        """
        ## 宛先、サーバーの入れ替え
        """
        ft = str(tofrom).split(">")
        return f"sav>{ft[0]}"

    async def glp(self, background: BackgroundTasks):
        from glaph import plot_hourly
        self.log.debug("@_prosess/mk_gl : Task Start")
        background.add_task(self.mk_gl)
        return self.standard_num("mk_gl", {"info": True, "detail": "Task started successfully"})

    async def get_glaph(self, background: BackgroundTasks):
        if self.glaph == "":
            self.log.error("@_prosess/get_gl : glaph is empty")
            return self.standard_num("get_gl", {"info": False, "detail": "GlaphOBJ is empty"})
        return self.standard_num("get_gl", {"gl":self.glaph})

    async def add(self, background: BackgroundTasks, local:bool=False, data:list=None):                               # log
        if local:
            lc_data = data
        else:
            lc_data = self.req
        if "num" not in lc_data.data or not isinstance(lc_data.data["num"], list):
            self.log.error("@/_prosess/add : Incorrect value")
            return self.standard_num("add", {"info": False, "detail": "Incorrect value"})
        for i in lc_data.data["num"]:
            self.people.append(i)

        if not local:
            background.add_task(self.writeread_file, "w")

        return self.standard_num("add", {"info": True, "lastest": len(self.people)})

    async def remov(self, background: BackgroundTasks, local:bool=False, data:int=None):                               # log
        if local:
            lc_data = data
        else:
            lc_data = self.req
        if "num" not in lc_data.data or not isinstance(lc_data.data["num"], int):
            self.log.error("@/_prosess/remov : Incorrect value")
            return self.standard_num("del", {"info": False, "detail": "Incorrect value"})
        if len(self.people) - lc_data.data["num"] < 0:
            self.log.error("@/_prosess/remov : Excessive num")
            return self.standard_num("del", {"info": False, "detail": "Incorrect value"})
        if len(self.people) - lc_data.data["num"] >= 0:
            del self.people[-lc_data.data["num"]:]

        if not local:
            background.add_task(self.writeread_file, "w")

        return self.standard_num("del", {"info": True, "lastest": len(self.people)})

    async def alld(self, background: BackgroundTasks):                                                                # log
        if ("plas","mins") not in self.req.data or not (isinstance(self.req.data["plas"], list), isinstance(self.req.data["mins"])):
            self.log.error("@/_prosess/alld : Incorrect value")
            return self.standard_num("alld", {"info": False, "detail": "Incorrect value"})
        rets = [self.add(local=True, data=self.req.data["plas"]), self.remov(local=True, data=self.req.data["mins"])]
        for i in rets:
            if not i["data"]["info"]:
                self.log.error(f"@/_prosess/alld({i['type']}) : Something Error")
                return self.standard_num("alld", {"info": False, "detail": f"{i["type"]}_{i['data']["detail"]}"})

        background.add_task(self.writeread_file, "w")
        return self.standard_num("alld", {"info": True, "lastest": len(self.people)})

    async def get_all(self, back:BackgroundTasks):
        return_data = {
            "people": len(self.people),
            "glaph": self.glaph
        }
        self.log.debug("@/_prosess/getall : Return All")
        return self.standard_num("getall", return_data)

    async def reset_all(self, background: BackgroundTasks):
        await self.writeread_file("r")
        background.add_task(self.mk_gl)
        self.log.debug("@/_prosess/reload : Reloaded")
        return self.standard_num("reload", {"info": True})


HEX64 = re.compile(r"[0-9a-f]{64}\Z")
TS = re.compile(r"(?:0|[1-9][0-9]*)\Z")
DOMAIN = b"HMAC-SHA256\n1\n"
async def check(requests: Request):
    headers = requests.scope["headers"]
    timestamps: list[bytes] = [
        value for name, value in headers
        if name.lower() == b"x-auth-timestamp"
    ]

    signatures: list[bytes] = [
        value for name, value in headers
        if name.lower() == b"x-auth-signature"
    ]
    if len(timestamps) != 1 or len(signatures) != 1:
        raise HTTPException(status_code=401)
    try:
        timestamp = timestamps[0].decode("ascii")
        signature = signatures[0].decode("ascii")
    except UnicodeDecodeError:
        raise HTTPException(status_code=401)

    if not TS.fullmatch(timestamp):
        raise HTTPException(status_code=401)
    if not HEX64.fullmatch(signature):
        raise HTTPException(status_code=401)

    if abs(int(time.time()) - int(timestamp)) > 40:
        raise HTTPException(status_code=401)

    method = requests.method
    raw_path = requests.scope.get("raw_path")
    query = requests.scope.get("query_string", b"")
    if not isinstance(raw_path, bytes):
        raise HTTPException(status_code=401)

    if not raw_path.startswith(b"/"):
        raise HTTPException(status_code=401)
    path = raw_path + (b"?" + query if query else b"")            #########

    body = await requests.body()
    body_hash = hashlib.sha256(body).hexdigest()

    key_index = (int(timestamp) // 60) % 30 +1                    # 鍵選択　60s
    with open(f"./keys/api_{key_index}.key", mode="rb") as f:
        selected_key = f.read()

    signing_base = (
        DOMAIN
        + timestamp.encode("ascii") + b"\n"
        + method.encode("ascii") + b"\n"
        + path + b"\n"
        + body_hash.encode("ascii") + b"\n"
    )
    expected = hmac.new(
        selected_key,
        signing_base,
        hashlib.sha256
    ).digest()
    if not hmac.compare_digest(
        expected,
        bytes.fromhex(signature)
    ):
        raise HTTPException(status_code=401)
    requests.state.client_ip = requests.client.host if requests.client else "Unknown"