import sys,subprocess,os
n,tag,url=sys.argv[1],sys.argv[2],sys.argv[3]
raw=f"/tmp/grab_{n}{tag}.mp3"
subprocess.run(["curl","-sL","-o",raw,url],check=True)
assert os.path.exists(raw) and os.path.getsize(raw)>1000, f"tiny {raw}"
out=f"/home/user/Doubao/chats/38458486221466626/增广贤文/音频/中间/{n}-{tag}.wav"
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",raw,"-ar","16000","-ac","1",out],check=True)
print(n,tag,os.path.getsize(out))
