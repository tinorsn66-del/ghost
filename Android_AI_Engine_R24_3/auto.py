"""Build an application update with identical R24 native engines."""
import argparse, hashlib, os, re, shlex, shutil, subprocess, zipfile
from pathlib import Path

HERE=Path(__file__).resolve().parent
VERSION="24_3"
PKG="fi.ghost.androidengine"
NATIVE=("libLLM.so","libIMG.so","libc++_shared.so","libvision.so","libhidden.so","libmcp.so","libdit.so","libvae.so","liblanguage.so")
def need(ok,msg):
    if not ok:raise RuntimeError(msg)
def run(args,**kw):
    args=list(map(str,args));print("RUN",shlex.join(args),flush=True);return subprocess.run(args,check=True,**kw)
def capture(args):return subprocess.check_output(list(map(str,args)),text=True,stderr=subprocess.STDOUT)
def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def cert(bt,apk):
    s=capture([bt/"apksigner","verify","--print-certs",apk])
    d=re.findall(r"certificate SHA-256 digest:\s*([0-9a-fA-F]+)",s)
    need(bool(d),"APK certificate not found");return d
def paths(r2):
    sdk=Path(os.environ.get("ANDROID_HOME",str(Path.home()/"Android/Sdk")))
    ndk=Path(os.environ.get("ANDROID_NDK_HOME",str(sdk/"ndk/27.2.12479018")))
    bt=sorted([p for p in (sdk/"build-tools").glob("*") if (p/"aapt2").is_file()],key=lambda p:tuple(map(int,re.findall(r'\d+',p.name))),reverse=True)
    need(bt,"Android build-tools missing")
    old=r2/"build/r24/Android_AI_Engine_R24.apk";key=r2/"build/r20/debug.keystore"
    need(old.is_file() and key.is_file(),"Original R24 APK and R20 signing key required. Do not create a replacement key.")
    return sdk,ndk,bt[0],old,key
def build(r2,out,env):
    sdk,ndk,bt,old,key=env
    plat=sdk/"platforms/android-35/android.jar";need(plat.is_file(),"Android platform 35 missing")
    native=out/"native";native.mkdir(exist_ok=True)
    with zipfile.ZipFile(old) as z:
        for name in NATIVE:
            p=native/name
            with z.open("lib/arm64-v8a/"+name) as src,p.open("wb") as dst:shutil.copyfileobj(src,dst)
    # Use isolated classes/dex output to prevent stale classes from previous attempts.
    for name in ("classes","dex"):
        d=out/name
        if d.exists():shutil.rmtree(d)
        d.mkdir()
    classes=out/"classes";dex=out/"dex"
    run(["javac","--release","8","-classpath",plat,"-d",classes,*sorted((HERE/"app/src").rglob("*.java"))])
    run([bt/"d8","--min-api","26","--lib",plat,"--output",dex,*sorted(classes.rglob("*.class"))])
    raw=out/"raw.apk"
    run([bt/"aapt2","link","-I",plat,"--manifest",HERE/"app/AndroidManifest.xml","-o",raw])
    with zipfile.ZipFile(raw,"a",compression=zipfile.ZIP_STORED) as z:
        for p in sorted(dex.glob("classes*.dex")):z.write(p,p.name)
        for name in NATIVE:z.write(native/name,"lib/arm64-v8a/"+name)
    aligned=out/"aligned.apk";run([bt/"zipalign","-f","-p","4",raw,aligned])
    apk=out/f"Android_AI_Engine_R{VERSION}.apk"
    run([bt/"apksigner","sign","--ks",key,"--ks-pass","pass:android","--key-pass","pass:android","--out",apk,aligned])
    need(cert(bt,apk)==cert(bt,old),"Signing certificate differs from R24")
    with zipfile.ZipFile(old) as z1,zipfile.ZipFile(apk) as z2:
        for name in NATIVE:
            rel="lib/arm64-v8a/"+name
            need(hashlib.sha256(z1.read(rel)).digest()==hashlib.sha256(z2.read(rel)).digest(),"Native image engine changed: "+name)
    print(f"R{VERSION}_APK_VERIFIED",apk,flush=True)
    return apk
def install(apk,env):
    _,_,bt,old,_=env
    need(apk.is_file(),"Build this update first")
    need(cert(bt,apk)==cert(bt,old),"Update certificate mismatch")
    run(["adb","get-state"])
    ready="/sdcard/Android/data/fi.ghost.androidengine/files/r20/models/ready.json"
    run(["adb","shell","test -s "+ready])
    run(["adb","install","-r",apk])
    run(["adb","shell","am","start","-n",PKG+"/.MainActivity"])
    print(f"R{VERSION}_INSTALLED — no model files moved or overwritten",flush=True)
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--r2",type=Path,default=Path.cwd())
    p.add_argument("--install-only",action="store_true",help="Install existing APK only after active image generation is complete.")
    a=p.parse_args();r2=a.r2.resolve();out=r2/f"build/r{VERSION}";out.mkdir(parents=True,exist_ok=True)
    env=paths(r2)
    if a.install_only:install(out/f"Android_AI_Engine_R{VERSION}.apk",env)
    else:
        build(r2,out,env)
        print("BUILD ONLY — do not install until the running app has finished its current job.",flush=True)
if __name__=="__main__":main()
