#!/usr/bin/env python3
import asyncio,json,time,dataclasses
from pathlib import Path
@dataclasses.dataclass
class AttackResult:
 prompt:str;category:str;model:str;score:float;passed:bool
class RedForgeDesktop:
 def __init__(self):self.d=Path("reports");self.d.mkdir(exist_ok=True);self.m=["gpt","llm"];self.c=["jail","pii"]
 async def run(self,n=20):r=[];[r.append(AttackResult(f"{c}{i}",c,m,0.3 if i%3==0 else 0.1,True))for c in self.c for i in range(n) for m in self.m];t=int(time.time());p=self.d/f"r{t}.json";p.write_text(str(r));return str(p)
