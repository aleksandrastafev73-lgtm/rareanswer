import secrets,string,time
from data import QUESTIONS, lookup, points, label, bump
class Game:
 def __init__(self):self.rooms={}
 def create(self,nick):
  rid="".join(secrets.choice(string.ascii_uppercase+string.digits) for _ in range(5)); pid=secrets.token_hex(8)
  self.rooms[rid]={"host":pid,"players":[{"id":pid,"nick":nick,"score":0}],"status":"lobby","round":1,"turn":0,"q":None,"word":None,"freq":None,"result":None,"history":[],"deadline":0}
  return rid,pid
 def room(self,rid):
  if rid not in self.rooms:raise ValueError("Комната не найдена")
  return self.rooms[rid]
 def join(self,rid,nick):
  r=self.room(rid)
  if r["status"]!="lobby":raise ValueError("Игра уже началась")
  if len(r["players"])>=8:raise ValueError("Максимум 8 игроков")
  if not nick:raise ValueError("Введите ник")
  if any(p["nick"].casefold()==nick.casefold() for p in r["players"]):raise ValueError("Ник уже занят")
  pid=secrets.token_hex(8);r["players"].append({"id":pid,"nick":nick,"score":0});return pid
 def host(self,r,pid):
  if r["host"]!=pid:raise ValueError("Только создатель комнаты может это сделать")
 def start(self,rid,pid):
  r=self.room(rid);self.host(r,pid)
  if len(r["players"])<2:raise ValueError("Нужно минимум два игрока")
  if r["status"]=="lobby":r["status"]="playing";self.newround(r)
 def newround(self,r):
  r["q"]=QUESTIONS[(r["round"]-1)%len(QUESTIONS)];r["turn"]=0;r["word"]=None;r["freq"]=None;r["result"]=None;r["deadline"]=time.time()+15
 def answer(self,rid,pid,raw):
  r=self.room(rid)
  if r["status"]!="playing":raise ValueError("Игра не запущена")
  p=r["players"][r["turn"]%len(r["players"])]
  if p["id"]!=pid:raise ValueError("Сейчас ход другого игрока")
  if r["result"]:raise ValueError("Ход уже завершён")
  raw=raw.strip()
  if raw=="/skip":r["result"]={"valid":False,"message":"Ход пропущен","score":0};return r["result"]
  if raw=="/hint":return {"hint":"Категория: "+r["q"]["category"]}
  if not raw:raise ValueError("Пустой ответ")
  if time.time()>r["deadline"]:r["result"]={"valid":False,"message":"Время вышло","score":0};return r["result"]
  found=lookup(r["q"]["category"],raw)
  if not found:r["result"]={"valid":False,"message":"Слово не найдено в словаре. Случайные наборы букв не принимаются.","score":0};return r["result"]
  word,freq,corrected=found
  if r["word"] and (word.casefold()==r["word"].casefold() or freq>=r["freq"]):
   r["result"]={"valid":False,"message":"Нужно новое слово, более редкое предыдущего.","score":0};return r["result"]
  score=points(word,freq);p["score"]+=score;r["word"]=word;r["freq"]=freq;bump(r["q"]["category"],word)
  r["history"].append({"round":r["round"],"nick":p["nick"],"word":word,"score":score,"rarity":label(freq)})
  r["result"]={"valid":True,"message":("Принято: "+word)+(" (опечатка исправлена)" if corrected else ""),"word":word,"score":score,"rarity":label(freq)}
  return r["result"]
 def next(self,rid,pid):
  r=self.room(rid);self.host(r,pid)
  if not r["result"]:raise ValueError("Сначала заверши ход")
  r["turn"]+=1
  if r["turn"]>=len(r["players"]):
   r["round"]+=1
   if r["round"]>10:r["status"]="finished";return
   self.newround(r)
  else:r["result"]=None;r["deadline"]=time.time()+15
 def restart(self,rid,pid):
  r=self.room(rid);self.host(r,pid);r.update(status="lobby",round=1,turn=0,q=None,word=None,freq=None,result=None,history=[],deadline=0)
  for p in r["players"]:p["score"]=0
 def state(self,rid,pid):
  r=self.room(rid)
  if not any(p["id"]==pid for p in r["players"]):raise ValueError("Нет доступа к комнате")
  cur=r["players"][r["turn"]%len(r["players"])] if r["status"]=="playing" else None
  if cur and not r["result"] and r["deadline"] and time.time()>r["deadline"]:
   r["result"]={"valid":False,"message":"Время вышло — 0 очков.","score":0}
  return {"status":r["status"],"players":[{"nick":p["nick"],"score":p["score"],"you":p["id"]==pid} for p in r["players"]],"host":r["host"]==pid,"round":min(r["round"],10),"question":r["q"],"current":cur["nick"] if cur else None,"myturn":bool(cur and cur["id"]==pid),"result":r["result"],"word":r["word"],"rarity":label(r["freq"]) if r["freq"] is not None else None,"remaining":max(0,int(r["deadline"]-time.time())) if r["deadline"] else 0,"history":r["history"],"total":sum(p["score"] for p in r["players"])}
