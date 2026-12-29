from flask import Flask, render_template, request, jsonify, session
from game import Game
import secrets
app=Flask(__name__); app.secret_key=secrets.token_hex(32); game=Game()
@app.get("/")
def home(): return render_template("index.html")
@app.post("/api/create")
def create():
 d=request.get_json() or {}; nick=str(d.get("nick","")).strip()[:20]
 if not nick:return jsonify(error="Введите ник"),400
 rid,pid=game.create(nick); session["rid"]=rid; session["pid"]=pid
 return jsonify(url=f"/room/{rid}")
@app.post("/api/join/<rid>")
def join(rid):
 d=request.get_json() or {}; nick=str(d.get("nick","")).strip()[:20]
 try: pid=game.join(rid,nick)
 except ValueError as e:return jsonify(error=str(e)),400
 session["rid"]=rid; session["pid"]=pid; return jsonify(url=f"/room/{rid}")
@app.get("/room/<rid>")
def room(rid):
 if session.get("rid")!=rid:return render_template("index.html",code=rid)
 return render_template("game.html",rid=rid)
@app.get("/api/state/<rid>")
def state(rid):
 try:return jsonify(game.state(rid,session.get("pid")))
 except ValueError as e:return jsonify(error=str(e)),404
@app.post("/api/start/<rid>")
def start(rid):
 try:game.start(rid,session.get("pid"));return jsonify(ok=True)
 except ValueError as e:return jsonify(error=str(e)),400
@app.post("/api/answer/<rid>")
def answer(rid):
 try:return jsonify(game.answer(rid,session.get("pid"),str((request.get_json() or {}).get("answer",""))))
 except ValueError as e:return jsonify(error=str(e)),400
@app.post("/api/next/<rid>")
def next_turn(rid):
 try:game.next(rid,session.get("pid"));return jsonify(ok=True)
 except ValueError as e:return jsonify(error=str(e)),400
@app.post("/api/restart/<rid>")
def restart(rid):
 try:game.restart(rid,session.get("pid"));return jsonify(ok=True)
 except ValueError as e:return jsonify(error=str(e)),400
if __name__=="__main__":app.run(host="0.0.0.0",port=5000,debug=True)
