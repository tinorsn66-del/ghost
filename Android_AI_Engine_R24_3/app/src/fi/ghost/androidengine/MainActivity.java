package fi.ghost.androidengine;

import android.app.Activity;
import android.app.ActivityManager;
import android.content.Intent;
import android.graphics.*;
import android.net.Uri;
import android.os.*;
import android.system.Os;
import android.view.*;
import android.widget.*;
import java.io.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;
import org.json.JSONObject;

public class MainActivity extends Activity {
    private static final int PICK=20, MIC_PERMISSION=23, CAMERA_PERMISSION=24;
    private static final int GREEN=0xff75dcc0, BG=0xff111820, PANEL=0xff1c2732;
    private File root,models;
    private EditText prompt;
    private TextView status, output;
    private ImageView image;
    private Button chat,vision,generate,test,stop,pick,clear;
    private MemoryStore store;
    private ChatPanel historyScroll;
    private Uri selected;
    private boolean attachmentPending;
    private Bitmap captured;
    private LocalVoice voice;
    private LocalCamera camera;
    private Button mic, cameraButton, talk;
    private boolean speakReplies, frontCamera, sensing, foreground;
    private AvatarView avatar;
    private Button showAvatar, chooseStyle, resetView;
    private boolean avatarVisible=true, portraitMode=true;
    private FrameLayout stage;
    private ImageView portrait;
    private TextView metrics;
    private LinearLayout toolsRow;
    private Bitmap ownPortrait;
    private Button portraitToggle, menu;
    private AvatarState currentAvatar=AvatarState.DEFAULT;
    private final Handler uiHandler=new Handler(Looper.getMainLooper());
    private final Runnable meterTick=new Runnable(){public void run(){if(isDestroyed())return;updateMetrics();uiHandler.postDelayed(this,2500);}};
    private int dp(float v){return Math.round(v*getResources().getDisplayMetrics().density);}
    private android.graphics.drawable.GradientDrawable panel(int color,int edge,int rounding){
        android.graphics.drawable.GradientDrawable g=new android.graphics.drawable.GradientDrawable();
        g.setColor(color);g.setCornerRadius(dp(rounding));g.setStroke(dp(1),edge);return g;
    }
    private void updateMetrics(){
        if(metrics==null)return;
        ActivityManager.MemoryInfo info=new ActivityManager.MemoryInfo();
        ((ActivityManager)getSystemService(ACTIVITY_SERVICE)).getMemoryInfo(info);
        Intent bat=registerReceiver(null,new android.content.IntentFilter(Intent.ACTION_BATTERY_CHANGED));
        int temp=bat==null?Integer.MIN_VALUE:bat.getIntExtra(android.os.BatteryManager.EXTRA_TEMPERATURE,Integer.MIN_VALUE);
        metrics.setText(String.format(Locale.ROOT,"RAM %.1f / %.1f GiB  ·  Battery %s",(info.totalMem-info.availMem)/1073741824d,info.totalMem/1073741824d,temp==Integer.MIN_VALUE?"—":String.format(Locale.ROOT,"%.1f °C",temp/10f)));
    }
    private void hideKeyboard(){
        ((android.view.inputmethod.InputMethodManager)getSystemService(INPUT_METHOD_SERVICE)).hideSoftInputFromWindow(prompt.getWindowToken(),0);
    }
    private Button icon(String glyph,String description,LinearLayout row){
        NeonButton b=new NeonButton(this,glyph,description);LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(0,dp(48),1);lp.setMargins(dp(3),0,dp(3),0);row.addView(b,lp);return b;
    }
    private void showMenu(){
        String[] commands={"Create own appearance (SANA HD)","Toggle voice output","Describe selected image","Generate image from text","Show images / avatar","Reset 3D view","Ask model to choose 3D test style","Run diagnostics","Clear conversation memory","Stop","Ask where to hold","Dismiss invitation"};
        new android.app.AlertDialog.Builder(this).setTitle("Controls").setItems(commands,(d,i)->{
            if(i==9){stop.performClick();return;}
            if(busy||sensing){status("Finish or stop the active operation first");return;}
            switch(i){
                case 0:start(()->createAppearance());break;
                case 1:talk.performClick();break;
                case 2:vision.performClick();break;
                case 3:generate.performClick();break;
                case 4:showAvatar.performClick();break;
                case 5:resetView.performClick();break;
                case 6:chooseStyle.performClick();break;
                case 7:test.performClick();break;
                case 8:clear.performClick();break;
                case 10:
                    portraitMode=false;displayAvatar(true);avatar.resetCamera();
                    start(()->avatarTurn(MotionPose.ASK,false));break;
                case 11:avatar.invite(null);break;
            }
        }).show();
    }
    private void createAppearance()throws Exception{
        File j=job();
        String question="Design your own adult female avatar. Decide hair, eyes, clothing, colors and setting yourself. Give a short English visual description, not dialogue. Describe an adult woman wearing clothes.";
        status("Choosing appearance…");
        String chosen=remembered(j,question,"chat_memory",64).trim();
        need(chosen.length()>=6&&chosen.length()<=1000&&!chosen.contains("<|"),"No usable appearance description");
        append("Appearance chosen by model: "+chosen);
        String caption="Photorealistic portrait of an adult woman, fully clothed, "+chosen.replaceAll("[\\r\\n]+"," ")+", natural pose, detailed face, cinematic lighting.";
        makeImage(caption,true);
    }
    private void speakingChanged(boolean active){if(avatar!=null)avatar.setSpeaking(active);}
    private void displayAvatar(boolean show){
        avatar.stopMotion();
        avatarVisible=show;
        boolean photo=show&&portraitMode&&ownPortrait!=null;
        avatar.setVisibility(show&&!photo?View.VISIBLE:View.GONE);
        portrait.setVisibility(photo?View.VISIBLE:View.GONE);
        image.setVisibility(show?View.GONE:View.VISIBLE);
        if(showAvatar!=null)showAvatar.setContentDescription(show?"Show images":"Show avatar");
    }
    private void applyAvatar(AvatarState a){
        if(a==null)return;
        currentAvatar=a;
        getSharedPreferences("r24_avatar",MODE_PRIVATE).edit().putString("style",a.style).putString("expression",a.expression).apply();
        ui(()->avatar.setAvatarState(a));
    }
    private void react(MotionPose.Reply reply){
        ui(()->{
            if(!foreground||cancelled||isDestroyed()||!avatarVisible||avatar.getVisibility()!=View.VISIBLE)return;
            avatar.invite(reply.hold);
            if(reply.hold!=null)historyScroll.setVisibility(View.GONE);
        });
        performGesture(reply.gesture);
    }
    private void performGesture(MotionPose.Gesture g){
        if(g==MotionPose.Gesture.STILL)return;
        ui(()->{
            if(!foreground||cancelled||isDestroyed()||!avatarVisible)return;
            if(avatar.getVisibility()==View.VISIBLE)avatar.play(g);
            else append("[Gesture: "+g.name().toLowerCase(Locale.ROOT)+" · 3D view only]");
        });
    }
    private void avatarTurn(String q, boolean style)throws Exception{
        File j=job();
        String question=q+(style?"\nChoose your own 3D test style. Reply with one line such as AVATAR: Silver. You may append an expression. Style options: silver, teal, violet, amber. Expression options: neutral, smile, curious, concerned.":"\nRespond briefly. If you want to change your appearance, add a separate line AVATAR <style> <expression>. Styles: silver, teal, violet, amber. Expressions: neutral, smile, curious, concerned.");
        // Qwen control delimiters are prohibited; angle-bracket examples above are plain text.
        MotionPose.Reply reply=new MotionPose.Reply(remembered(j,style?question:MotionPose.ASK.equals(q)?q:q+MotionPose.REQUEST,"chat_memory",64));
        String answer=reply.display();
        react(reply);
        AvatarState a=AvatarState.parse(answer,currentAvatar);
        String visible=AvatarState.strip(answer);
        if(a!=null){applyAvatar(a);if(visible.isEmpty())visible="Avatar changed to "+a.style+" / "+a.expression+"."; }
        else if(style){visible="No valid avatar command. Model replied: "+answer;}
        if(visible.isEmpty())visible=answer;
        store.add("chat",q,visible,"",a==null?"":"Avatar: "+a.style+" / "+a.expression);
        append(visible);say(visible);
    }
    private volatile java.lang.Process active;
    private volatile boolean cancelled, busy;
    private final ExecutorService worker=Executors.newSingleThreadExecutor();
    private final ScheduledExecutorService timer=Executors.newSingleThreadScheduledExecutor();
    private void ui(Runnable r){runOnUiThread(r);}
    private void status(String s){ui(()->status.setText(s));}
    private void append(String s){ui(()->{output.append(s+"\n\n");if(output.length()>32000)output.setText(output.getText().subSequence(output.length()-24000,output.length()));historyScroll.post(()->historyScroll.fullScroll(View.FOCUS_DOWN));});}
    private static void need(boolean b,String m)throws IOException{if(!b)throw new IOException(m);}
    private static void mkdir(File f)throws IOException{need(f.isDirectory()||f.mkdirs(),"Cannot create "+f.getName());}
    private static void write(File f,String s)throws IOException{try(OutputStream o=new FileOutputStream(f)){o.write(s.getBytes(StandardCharsets.UTF_8));}}
    private static String read(File f)throws IOException{try(InputStream i=new FileInputStream(f);ByteArrayOutputStream o=new ByteArrayOutputStream()){byte[] b=new byte[8192];int n;while((n=i.read(b))!=-1){o.write(b,0,n);need(o.size()<2*1024*1024,"Text output too large");}return o.toString("UTF-8");}}
    private static void link(File src,File dst)throws Exception{need(src.isFile()&&src.length()>0,"Missing "+src.getName());Os.symlink(src.getAbsolutePath(),dst.getAbsolutePath());}
    private void group(String name,File dest)throws Exception{
        File[] paths=new File(models,name).listFiles();need(paths!=null&&paths.length>0,"Missing models: "+name);
        for(File f:paths)if(f.isFile())link(f,new File(dest,f.getName()));
    }
    private File job()throws Exception{
        File f=new File(root,"jobs/"+UUID.randomUUID());mkdir(f);return f;
    }
    private File part(File f,String n)throws Exception{File p=new File(f,n);mkdir(p);return p;}
    private void requireReady()throws Exception{
        File f=new File(models,"ready.json");
        need(f.isFile()&&new JSONObject(read(f)).getString("stage").equals("assets_verified"),"Model provisioning incomplete. Run R20 auto.py.");
    }
    private void memory()throws Exception{
        ActivityManager.MemoryInfo i=new ActivityManager.MemoryInfo();
        ((ActivityManager)getSystemService(ACTIVITY_SERVICE)).getMemoryInfo(i);
        need(i.availMem>=2500L*1024*1024,"Free RAM below 2500 MiB; close other apps.");
    }
    private String run(File job,String exe,String marker,long seconds,String... args)throws Exception{
        if(cancelled)throw new InterruptedException("Stopped");
        memory();
        File bin=new File(getApplicationInfo().nativeLibraryDir,"lib"+exe+".so");
        need(bin.isFile()&&bin.canExecute(),"Native executable unavailable: "+exe);
        ArrayList<String> cmd=new ArrayList<>();cmd.add(bin.getAbsolutePath());Collections.addAll(cmd,args);
        ProcessBuilder pb=new ProcessBuilder(cmd);pb.directory(job);pb.redirectErrorStream(true);
        pb.environment().put("LD_LIBRARY_PATH",getApplicationInfo().nativeLibraryDir);
        java.lang.Process p=pb.start();active=p;
        if(cancelled)p.destroyForcibly();
        ScheduledFuture<?> watchdog=timer.schedule(()->p.destroyForcibly(),seconds,TimeUnit.SECONDS);
        StringBuilder text=new StringBuilder();
        try(BufferedReader r=new BufferedReader(new InputStreamReader(p.getInputStream(),StandardCharsets.UTF_8));
            PrintWriter log=new PrintWriter(new OutputStreamWriter(new FileOutputStream(new File(job,exe+".log")),StandardCharsets.UTF_8))){
            String line;while((line=r.readLine())!=null){
                log.println(line);log.flush();if(text.length()<500000)text.append(line).append('\n');
                if(line.startsWith("R21_CONTEXT ")){String[] fields=line.split(" ");if(fields.length==3)status("Memory: "+fields[1]+" events · "+fields[2]+" input tokens");}
                if(line.startsWith("Step ")||line.startsWith("DiT ")||line.startsWith("Tile ")||line.startsWith("R20_VISION_PARITY"))status(line);
                if(cancelled)p.destroyForcibly();
            }
            int rc=p.waitFor();
            if(cancelled)throw new InterruptedException("Stopped");
            need(rc==0&&text.indexOf(marker)>=0,exe+" failed ("+rc+"): "+text.substring(Math.max(0,text.length()-500)));
            return text.toString();
        }finally{watchdog.cancel(false);if(p.isAlive())p.destroyForcibly();active=null;}
    }
    private String language(File j,String q,String mode,int tokens)throws Exception{
        write(new File(j,"prompt.txt"),q);
        File cfg=new File(models,"llm/config.json");
        String s=run(j,"language","R20_RESPONSE_END",300,cfg.getAbsolutePath(),j.getAbsolutePath(),mode,Integer.toString(tokens));
        int a=s.indexOf("R20_RESPONSE_BEGIN"),b=s.indexOf("R20_RESPONSE_END");
        need(a>=0&&b>a,"No response markers");
        String result=s.substring(a+"R20_RESPONSE_BEGIN".length(),b).trim();
        need(!result.isEmpty(),"Empty response");return result;
    }
    private String remembered(File j,String q,String mode,int tokens)throws Exception{
        MemoryStore.writeContext(new File(j,"memory.bin"),store.recent(512),q);
        return language(j,q,mode,tokens);
    }
    private void chatTurn(String q)throws Exception{
        File j=job();
        MotionPose.Reply reply=new MotionPose.Reply(remembered(j,q+MotionPose.REQUEST,"chat_memory",64));
        String answer=reply.display();
        store.add("chat",q,answer,"",reply.gesture==MotionPose.Gesture.STILL?"":"Gesture: "+reply.gesture.name());
        react(reply);
        append(answer);
        say(answer);
    }
    private void memoryFixture()throws Exception{
        String name="r21-test-"+UUID.randomUUID()+".db";
        MemoryStore probe=new MemoryStore(this,name);
        String id;
        try{
            id=probe.identity();
            probe.add("chat","My favorite color is cobalt blue.","I will remember that your favorite color is cobalt blue.","","");
            probe.close();
            probe=new MemoryStore(this,name);
            need(id.equals(probe.identity())&&probe.count()==1,"Memory did not survive database reopening");
            File j=job();
            String query="What is my favorite color?";
            MemoryStore.writeContext(new File(j,"memory.bin"),probe.recent(12),query);
            String answer=language(j,query,"chat_memory",32);
            need(read(new File(j,"language.log")).contains("R21_CONTEXT 1 "),"Stored turn not passed to native model");
            append("Memory recall test: "+answer);
            need(answer.toLowerCase(Locale.ROOT).contains("blue"),"Memory arrived but model recall is not correct");
            append("R21_MEMORY_PASS — database reopened and model recalled the test fact");
        }finally{probe.close();deleteDatabase(name);}
    }
    private void fixture()throws Exception{
        File j=job();
        status("Testing shared language model...");
        String reply=language(j,"What is 2 + 2?","chat",24);append("Text test: "+reply);
        need(reply.contains("4"),"Text smoke test did not contain 4");
        File v=part(j,"vision");group("fixture",v);
        status("Testing known vision fixture...");
        String result=run(v,"vision","R20_VISION_PASS",300,new File(models,"vision/vision.mnn").getAbsolutePath(),v.getAbsolutePath());
        need(result.contains("R20_VISION_PARITY"),"Missing vision parity check");
        // fixture prompt is read, not modified: copy into new subjob to avoid symlink overwrite.
        File lang=part(j,"vision_language");link(new File(v,"visual.bin"),new File(lang,"visual.bin"));link(new File(v,"tokens.txt"),new File(lang,"tokens.txt"));
        String answer=language(lang,read(new File(v,"prompt.txt")),"vision",32);
        need(read(new File(lang,"language.log")).contains("R20_VISION_TOKENS_PASS"),"Vision token proof missing");
        append("Vision test (review meaning): "+answer);
        write(new File(root,"smoke.ok"),"text and vision fixture executed; review response\n");
        append("R20_SMOKE_PASS — inspect the actual replies");
        memoryFixture();
    }
    private Bitmap decode(Uri u)throws Exception{
        if(Build.VERSION.SDK_INT>=28){
            return ImageDecoder.decodeBitmap(ImageDecoder.createSource(getContentResolver(),u),(decoder,info,source)->{
                int w=info.getSize().getWidth(),h=info.getSize().getHeight();
                double scale=Math.min(1.0,2048.0/Math.max(w,h));
                decoder.setTargetSize(Math.max(1,(int)(w*scale)),Math.max(1,(int)(h*scale)));decoder.setAllocator(ImageDecoder.ALLOCATOR_SOFTWARE);
            });
        }
        BitmapFactory.Options opt=new BitmapFactory.Options();opt.inJustDecodeBounds=true;
        try(InputStream f=getContentResolver().openInputStream(u)){BitmapFactory.decodeStream(f,null,opt);}
        int factor=1;while(Math.max(opt.outWidth,opt.outHeight)/factor>2048)factor*=2;
        opt.inSampleSize=factor;opt.inJustDecodeBounds=false;
        try(InputStream f=getContentResolver().openInputStream(u)){return BitmapFactory.decodeStream(f,null,opt);}
    }
    private void encode(Bitmap src, File dst)throws Exception{
        need(src!=null,"Cannot decode image");
        // Black padding and RGB [0,1] match MobileCLIP. Android bilinear differs from PIL bicubic.
        Bitmap b=Bitmap.createBitmap(1024,1024,Bitmap.Config.ARGB_8888);
        Canvas c=new Canvas(b);c.drawColor(Color.BLACK);
        float s=1024f/Math.max(src.getWidth(),src.getHeight());
        float w=src.getWidth()*s,h=src.getHeight()*s;
        c.drawBitmap(src,null,new RectF((1024-w)/2,(1024-h)/2,(1024+w)/2,(1024+h)/2),new Paint(Paint.FILTER_BITMAP_FLAG));
        int[] pixels=new int[1024*1024];b.getPixels(pixels,0,1024,0,0,1024,1024);b.recycle();
        try(OutputStream o=new BufferedOutputStream(new FileOutputStream(dst))){
            ByteBuffer bb=ByteBuffer.allocate(4096*4).order(ByteOrder.LITTLE_ENDIAN);
            for(int shift:new int[]{16,8,0})for(int p:pixels){bb.putFloat(((p>>shift)&255)/255f);if(!bb.hasRemaining()){o.write(bb.array());bb.clear();}}
            if(bb.position()>0)o.write(bb.array(),0,bb.position());
        }
    }
    private void understand(String q,Uri u)throws Exception{
        understandBitmap(q,decode(u));
    }
    private void understandBitmap(String q,Bitmap b)throws Exception{understandBitmap(q,b,true);}
    private void understandBitmap(String q,Bitmap b,boolean preview)throws Exception{
        File j=job();encode(b,new File(j,"images.bin"));
        if(preview)ui(()->{image.setImageBitmap(b);displayAvatar(false);});status("Reading image on device...");
        run(j,"vision","R20_VISION_PASS",300,new File(models,"vision/vision.mnn").getAbsolutePath(),j.getAbsolutePath());
        status("Generating image response...");
        String answer=remembered(j,q,"vision_memory",64);
        File saved=new File(j,"seen.png");
        try(OutputStream o=new FileOutputStream(saved)){need(b.compress(Bitmap.CompressFormat.PNG,100,o),"Image preview save failed");}
        store.add("vision",q,answer,"jobs/"+j.getName()+"/seen.png","Saved image preview");
        append(answer);
        say(answer);
    }
    private Bitmap ppm(File path)throws Exception{
        try(DataInputStream d=new DataInputStream(new BufferedInputStream(new FileInputStream(path)))){
            String magic=d.readLine(),size=d.readLine(),max=d.readLine();
            need("P6".equals(magic)&&"1024 1024".equals(size)&&"255".equals(max),"Unexpected output PPM");
            byte[] data=new byte[1024*1024*3];d.readFully(data);need(d.read()==-1,"Extra PPM bytes");
            int[] p=new int[1024*1024];for(int i=0;i<p.length;i++)p[i]=0xff000000|((data[i*3]&255)<<16)|((data[i*3+1]&255)<<8)|(data[i*3+2]&255);
            return Bitmap.createBitmap(p,1024,1024,Bitmap.Config.ARGB_8888);
        }
    }
    private void makeImage(String q)throws Exception{makeImage(q,false);}
    private void makeImage(String q,boolean selfPortrait)throws Exception{
        File j=job(),h=part(j,"hidden"),m=part(j,"mcp"),d=part(j,"dit"),v=part(j,"vae");
        for(String name:new String[]{"prefix.txt","suffix.txt","baseline_caption.txt","baseline_ids.txt"})link(new File(models,"llm/"+name),new File(h,name));
        write(new File(h,"caption.txt"),q);
        status("Text conditioning...");run(h,"hidden","R19_HIDDEN_PASS",300,new File(models,"llm/config.json").getAbsolutePath(),h.getAbsolutePath(),"generate");
        int n=Integer.parseInt(read(new File(h,"native_ids.txt")).trim().split("\\s+")[0]);
        need(n>=1&&n<=512&&new File(h,"hidden.bin").length()==4L*n*896*4,"Invalid hidden output");
        group("mcp",m);link(new File(h,"hidden.bin"),new File(m,"hidden.bin"));write(new File(m,"seq.txt"),n+"\n");
        status("Connector...");run(m,"mcp","R19_MCP_PASS",180,new File(m,"mcp.mnn").getAbsolutePath(),m.getAbsolutePath());
        group("dit",d);for(String s:new String[]{"cond0.bin","cond1.bin"})link(new File(m,s),new File(d,s));write(new File(d,"seq.txt"),n+"\n");
        long seed=new java.security.SecureRandom().nextLong()&Long.MAX_VALUE;write(new File(d,"seed.txt"),seed+"\n");
        status("Denoising 20 steps...");run(d,"dit","R19_DIT_COMPLETE",1800,"cpu",d.getAbsolutePath());
        need(new File(d,"final.bin").length()==32768*4,"Bad final latent");
        group("vae",v);link(new File(d,"final.bin"),new File(v,"latent.bin"));
        status("Decoding 1024 × 1024...");run(v,"vae","VAE_COMPLETE",1800,"cpu",v.getAbsolutePath());
        Bitmap b=ppm(new File(v,"image.ppm"));File png=new File(j,"image.png");
        try(OutputStream o=new FileOutputStream(png)){need(b.compress(Bitmap.CompressFormat.PNG,100,o),"PNG save failed");}
        String detail=n+" tokens · seed "+seed+" · 1024 × 1024";
        store.add("generated",q,"Image generated locally.","jobs/"+j.getName()+"/image.png",detail);
        if(selfPortrait){
            File tmp=new File(root,"own_portrait.partial"),dest=new File(root,"own_portrait.png");
            try(OutputStream o=new FileOutputStream(tmp)){need(b.compress(Bitmap.CompressFormat.PNG,100,o),"Portrait write failed");}
            Os.rename(tmp.getAbsolutePath(),dest.getAbsolutePath());
            write(new File(root,"own_portrait_prompt.txt"),q);
            ui(()->{ownPortrait=b;portrait.setImageBitmap(b);portraitMode=true;displayAvatar(true);});
            append("Own portrait created locally · "+detail);
        }else{ui(()->{captured=b;selected=null;image.setImageBitmap(b);displayAvatar(false);});append("Image created locally · "+detail);}
    }
    private void setBusy(boolean b){
        busy=b;ui(()->refreshControls());
    }
    private interface Task{void exec()throws Exception;}
    private void start(Task t){
        if(busy||sensing)return;avatar.invite(null);voice.stopListening();voice.stopSpeech();cancelled=false;setBusy(true);
        worker.submit(()->{try{requireReady();t.exec();status("Ready");}catch(Exception e){status(cancelled?"Stopped":"Error");append(cancelled?"Stopped by user":String.valueOf(e.getMessage()));}finally{setBusy(false);}});
    }
    private void refreshControls(){
        boolean idle=!busy&&!sensing;
        for(Button x:new Button[]{chat,vision,generate,test,pick,clear,mic,cameraButton,talk})if(x!=null)x.setEnabled(idle);
        if(mic!=null&&voice!=null&&voice.isListening())mic.setEnabled(true);
        if(stop!=null)stop.setEnabled(busy||sensing);if(menu!=null)((NeonButton)menu).symbol(busy||sensing?"stop":"more",busy||sensing?"Stop":"More controls");
        if(avatar!=null)avatar.setTouchEnabled(idle);
        if(chooseStyle!=null)chooseStyle.setEnabled(idle);
    }
    private void say(String answer){ui(()->{if(speakReplies&&foreground&&!isFinishing()&&!isDestroyed()&&!cancelled)voice.speak(answer);});}
    private void microphone(){
        if(busy)return;
        if(voice.isListening()){voice.stopListening();status("Microphone stopped");return;}
        if(checkSelfPermission(android.Manifest.permission.RECORD_AUDIO)!=android.content.pm.PackageManager.PERMISSION_GRANTED){
            requestPermissions(new String[]{android.Manifest.permission.RECORD_AUDIO},MIC_PERMISSION);return;
        }
        voice.listen();
    }
    private void cameraChoice(){
        if(busy||sensing)return;
        new android.app.AlertDialog.Builder(this).setTitle("Capture one photo").setItems(new String[]{"Rear camera","Front camera"},(d,i)->{
            frontCamera=i==1;
            if(checkSelfPermission(android.Manifest.permission.CAMERA)!=android.content.pm.PackageManager.PERMISSION_GRANTED)
                requestPermissions(new String[]{android.Manifest.permission.CAMERA},CAMERA_PERMISSION);
            else capturePhoto();
        }).show();
    }
    private void capturePhoto(){
        if(busy||sensing)return;
        voice.stopSpeech();sensing=true;refreshControls();status("Capturing photo…");
        camera.capture(frontCamera,getWindowManager().getDefaultDisplay().getRotation(),new LocalCamera.Listener(){
            public void captured(Bitmap b){
                sensing=false;refreshControls();attachmentPending=false;selected=null;
                String ask=query().isEmpty()?"Describe this image.":query();prompt.setText("");hideKeyboard();
                if(frontCamera){captured=null;start(()->understandBitmap(ask,b,false));}
                else{captured=b;start(()->understandBitmap(ask,b,true));}
            }
            public void failed(String reason){sensing=false;refreshControls();status(reason);}
        });
    }
    @Override public void onRequestPermissionsResult(int code,String[] permissions,int[] grants){
        super.onRequestPermissionsResult(code,permissions,grants);
        if(grants.length==0||grants[0]!=android.content.pm.PackageManager.PERMISSION_GRANTED){status("Permission denied");return;}
        if(code==MIC_PERMISSION)microphone();else if(code==CAMERA_PERMISSION)capturePhoto();
    }
    private String query(){return prompt.getText().toString().trim();}
    private void restoreHistory(){
        List<MemoryStore.Event> events=store.recent(20);
        Collections.reverse(events);
        output.setText("");
        File latest=null;
        for(MemoryStore.Event e:events){
            output.append(("chat".equals(e.kind)?"You: ":"vision".equals(e.kind)?"Image question: ":"Image prompt: ")+e.prompt+"\n\n"+e.reply+"\n"+e.detail+"\n\n");
            if(!e.image.isEmpty()){
                File f=new File(root,e.image);
                if(f.isFile())latest=f;
            }
        }
        if(latest!=null){Bitmap b=BitmapFactory.decodeFile(latest.getAbsolutePath());if(b!=null)image.setImageBitmap(b);}
        historyScroll.post(()->historyScroll.fullScroll(View.FOCUS_DOWN));
    }
    private void deleteTree(File f)throws IOException{
        if(java.nio.file.Files.isSymbolicLink(f.toPath())){need(f.delete(),"Cannot remove link");return;}
        if(f.isDirectory()){File[] children=f.listFiles();need(children!=null,"Cannot list jobs");for(File c:children)deleteTree(c);}
        if(f.exists())need(f.delete(),"Cannot remove R21 job");
    }
    private void clearMemory(){
        if(busy)return;
        new android.app.AlertDialog.Builder(this).setTitle("Clear R21 memory?")
            .setMessage("Delete this version's conversation records, saved images and job logs. Keep the identity, R20 files and model weights.")
            .setNegativeButton("Cancel",null).setPositiveButton("Clear",(dialog,which)->{
                if(busy)return;setBusy(true);worker.submit(()->{try{
                    deleteTree(new File(root,"jobs"));store.clear();ui(()->{output.setText("");image.setImageDrawable(null);captured=null;selected=null;attachmentPending=false;});status("Memory cleared · identity retained");
                }catch(Exception e){append("Clear incomplete: "+e.getMessage());}finally{setBusy(false);}});
            }).show();
    }
    private Button button(String text,LinearLayout p){Button b=new Button(this);b.setText(text);b.setAllCaps(false);p.addView(b,new LinearLayout.LayoutParams(0,-2,1));return b;}
    @Override public void onCreate(Bundle state){
        super.onCreate(state);getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        root=new File(getFilesDir(),"r21");
        File external=getExternalFilesDir(null);models=external==null?new File(getFilesDir(),"unavailable"):new File(external,"r20/models");
        store=new MemoryStore(this,"r21_memory.db");
        getWindow().setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE|WindowManager.LayoutParams.SOFT_INPUT_STATE_ALWAYS_HIDDEN);
        if(Build.VERSION.SDK_INT>=30)getWindow().setDecorFitsSystemWindows(false);
        getWindow().setStatusBarColor(0xff0d0819);getWindow().setNavigationBarColor(0xff0d0819);
        LinearLayout shell=new LinearLayout(this);shell.setOrientation(LinearLayout.VERTICAL);shell.setPadding(dp(8),dp(4),dp(8),dp(8));
        shell.setBackground(new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,new int[]{0xff10091c,0xff27113c,0xff0c0914}));
        stage=new FrameLayout(this);shell.addView(stage,new LinearLayout.LayoutParams(-1,0,1));
        image=new ImageView(this);image.setScaleType(ImageView.ScaleType.FIT_CENTER);image.setBackgroundColor(0xff100c20);
        stage.addView(image,new FrameLayout.LayoutParams(-1,-1));
        avatar=new AvatarView(this);stage.addView(avatar,new FrameLayout.LayoutParams(-1,-1));
        portrait=new ImageView(this);portrait.setScaleType(ImageView.ScaleType.CENTER_CROP);stage.addView(portrait,new FrameLayout.LayoutParams(-1,-1));
        ownPortrait=BitmapFactory.decodeFile(new File(root,"own_portrait.png").getAbsolutePath());if(ownPortrait!=null)portrait.setImageBitmap(ownPortrait);
        android.content.SharedPreferences pref=getSharedPreferences("r24_avatar",MODE_PRIVATE);
        AvatarState initial=AvatarState.parse("AVATAR "+pref.getString("style","silver")+" "+pref.getString("expression","neutral"));
        if(initial!=null){currentAvatar=initial;avatar.setAvatarState(initial);}
        avatar.holdListener=(region,ms)->{
            if(!foreground||busy||sensing)return;
            String q=String.format(Locale.ROOT,"I held your %s for %.1f seconds and let go.",region,ms/1000.0);
            historyScroll.setVisibility(View.VISIBLE);
            append("[Hold] "+q);start(()->avatarTurn(q,false));
        };
        avatar.setListener((region,x,y,pressure)->{
            if(busy||sensing)return;
            String q=String.format(Locale.ROOT,"Avatar touch event: %s, screen position %.2f %.2f, touch pressure reading %.2f (not calibrated physical force).",region,x,y,pressure);
            append("[Touch] "+region);start(()->avatarTurn(q,false));
        });
        status=new TextView(this);status.setTextColor(0xffdcb4ff);status.setTextSize(12);status.setMaxLines(2);status.setPadding(dp(10),dp(5),dp(10),dp(5));status.setBackground(panel(0xcc170c27,0xff735096,14));
        status.setText(new File(models,"ready.json").isFile()?"Ready · local":"Waiting for models");
        FrameLayout.LayoutParams sp=new FrameLayout.LayoutParams(-2,-2,Gravity.TOP|Gravity.END);sp.setMargins(dp(8),dp(6),dp(6),0);stage.addView(status,sp);
        stage.setMotionEventSplittingEnabled(false);
        historyScroll=new ChatPanel(this);historyScroll.setFillViewport(false);historyScroll.setBackground(panel(0xe3221434,0xff9662c7,16));
        output=new TextView(this);output.setTextColor(0xfff1e7fa);output.setTextSize(14);output.setPadding(dp(12),dp(9),dp(12),dp(9));
        historyScroll.addView(output,new ScrollView.LayoutParams(-1,-2));
        FrameLayout.LayoutParams hp=new FrameLayout.LayoutParams(dp(190),dp(150),Gravity.END|Gravity.BOTTOM);hp.setMargins(dp(8),0,dp(6),dp(12));stage.addView(historyScroll,hp);
        stage.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,orr,ob)->historyScroll.fit(r-l,b-t));
        toolsRow=new LinearLayout(this);toolsRow.setPadding(0,dp(5),0,dp(7));shell.addView(toolsRow);
        Button messages=icon("chat","Show or hide messages",toolsRow);
        mic=icon("mic","Microphone",toolsRow);cameraButton=icon("camera","Camera",toolsRow);pick=icon("image","Choose image",toolsRow);
        portraitToggle=icon("cube","Switch portrait or 3D touch view",toolsRow);menu=icon("more","More controls",toolsRow);
        messages.setOnClickListener(v->historyScroll.setVisibility(historyScroll.getVisibility()==View.VISIBLE?View.GONE:View.VISIBLE));
        portraitToggle.setOnClickListener(v->{portraitMode=!portraitMode;displayAvatar(true);if(ownPortrait==null){portraitMode=false;status("3D · gestures enabled");}else status(portraitMode?"Own portrait":"3D touch prototype");});
        menu.setOnClickListener(v->{if(busy||sensing)stop.performClick();else showMenu();});
        LinearLayout compose=new LinearLayout(this);compose.setGravity(Gravity.CENTER_VERTICAL);compose.setPadding(dp(10),dp(3),dp(4),dp(3));compose.setBackground(panel(0xff20112f,0xffb66aff,24));shell.addView(compose,new LinearLayout.LayoutParams(-1,-2));
        prompt=new EditText(this);prompt.setTextColor(Color.WHITE);prompt.setHintTextColor(0xffae9bbb);prompt.setHint("Write a message…");prompt.setTextSize(16);prompt.setSingleLine(false);prompt.setInputType(android.text.InputType.TYPE_CLASS_TEXT|android.text.InputType.TYPE_TEXT_FLAG_MULTI_LINE|android.text.InputType.TYPE_TEXT_FLAG_CAP_SENTENCES);prompt.setMinLines(1);prompt.setMaxLines(4);prompt.setBackgroundColor(Color.TRANSPARENT);prompt.setPadding(dp(4),dp(8),dp(4),dp(8));compose.addView(prompt,new LinearLayout.LayoutParams(0,-2,1));
        chat=new NeonButton(this,"send","Send");
        compose.addView(chat,new LinearLayout.LayoutParams(dp(48),dp(44)));
        metrics=new TextView(this);metrics.setTextSize(11);metrics.setTextColor(0xffc7b5d6);metrics.setGravity(Gravity.CENTER);metrics.setPadding(0,dp(6),0,dp(2));shell.addView(metrics);
        // Keep existing engine actions as detached buttons; only accessible through explicit controls menu.
        vision=new Button(this);generate=new Button(this);test=new Button(this);clear=new Button(this);stop=new Button(this);talk=new Button(this);showAvatar=new Button(this);chooseStyle=new Button(this);resetView=new Button(this);stop.setEnabled(false);
        // A visible stop control replaces the overflow while a task is active (long-press also opens menu).
        menu.setOnLongClickListener(v->{showMenu();return true;});
        shell.setOnApplyWindowInsetsListener((view,insets)->{
            if(Build.VERSION.SDK_INT>=30){
                android.graphics.Insets bars=insets.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout());
                android.graphics.Insets ime=insets.getInsets(WindowInsets.Type.ime());
                boolean typing=insets.isVisible(WindowInsets.Type.ime());
                shell.setPadding(dp(8)+bars.left,dp(4)+bars.top,dp(8)+bars.right,dp(8)+Math.max(bars.bottom,ime.bottom));
                toolsRow.setVisibility(typing?View.GONE:View.VISIBLE);metrics.setVisibility(typing?View.GONE:View.VISIBLE);
                if(typing){historyScroll.setVisibility(View.VISIBLE);historyScroll.post(()->historyScroll.fullScroll(View.FOCUS_DOWN));}
            }
            return insets;
        });
        chat.setOnClickListener(v->{String q=query();if(busy||sensing)return;
            if(attachmentPending&&selected!=null){Uri uri=selected;attachmentPending=false;selected=null;String ask=q.isEmpty()?"Describe this image.":q;append("Image: "+ask);hideKeyboard();prompt.setText("");start(()->understand(ask,uri));return;}
            if(q.isEmpty())return;append("You: "+q);hideKeyboard();prompt.setText("");start(()->chatTurn(q));});
        pick.setOnClickListener(v->{Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);i.setType("image/*");i.addCategory(Intent.CATEGORY_OPENABLE);startActivityForResult(i,PICK);});
        vision.setOnClickListener(v->{String q=query();Uri u=selected;Bitmap b=captured;String ask=q.isEmpty()?"Describe this image.":q;
            if(b!=null||u!=null){attachmentPending=false;hideKeyboard();prompt.setText("");if(b!=null)start(()->understandBitmap(ask,b));else start(()->understand(ask,u));}else status("Choose or capture an image first");});
        generate.setOnClickListener(v->{String q=query();if(q.isEmpty())return;append("Image prompt: "+q);hideKeyboard();prompt.setText("");start(()->makeImage(q));});
        test.setOnClickListener(v->start(()->fixture()));clear.setOnClickListener(v->clearMemory());
        stop.setOnClickListener(v->{avatar.stopMotion();voice.stopListening();voice.stopSpeech();camera.cancel();sensing=false;refreshControls();cancelled=true;java.lang.Process p=active;if(p!=null)p.destroyForcibly();status(busy?"Stopping…":"Stopped");});
        camera=new LocalCamera(this);
        voice=new LocalVoice(this,new LocalVoice.Listener(){
            public void status(String s){MainActivity.this.status(s);}
            public void heard(String s){prompt.setText(s);prompt.setSelection(prompt.length());MainActivity.this.status("Review transcript · press Chat");}
            public void listening(boolean active){sensing=active;((NeonButton)mic).symbol(active?"stop":"mic",active?"Cancel microphone":"Microphone");refreshControls();}
            public void speaking(boolean active){ui(()->speakingChanged(active));}
        });
        mic.setOnClickListener(v->microphone());cameraButton.setOnClickListener(v->cameraChoice());
        talk.setOnClickListener(v->{speakReplies=!speakReplies;talk.setText(speakReplies?"Voice: on":"Voice: off");if(!speakReplies)voice.stopSpeech();});
        showAvatar.setOnClickListener(v->displayAvatar(!avatarVisible));
        resetView.setOnClickListener(v->avatar.resetCamera());
        chooseStyle.setOnClickListener(v->start(()->avatarTurn("Choose your avatar appearance.",true)));
        displayAvatar(true);
        shell.setFocusableInTouchMode(true);setContentView(shell);shell.requestFocus();shell.requestApplyInsets();uiHandler.post(meterTick);
        try{restoreHistory();append("Local identity "+store.identity().substring(0,8)+" · "+store.count()+" remembered events");}catch(Exception e){append("Memory error: "+e.getMessage());}
    }
    @Override protected void onActivityResult(int request,int result,Intent data){
        super.onActivityResult(request,result,data);
        if(request==PICK&&result==RESULT_OK&&data!=null){selected=data.getData();captured=null;attachmentPending=selected!=null;status("Image attached · Send to describe");}
    }
    @Override protected void onResume(){super.onResume();foreground=true;}
    @Override protected void onPause(){foreground=false;avatar.stopMotion();super.onPause();if(voice!=null){voice.stopListening();voice.stopSpeech();}if(camera!=null)camera.cancel();sensing=false;refreshControls();}
    @Override protected void onDestroy(){if(voice!=null)voice.close();if(camera!=null)camera.cancel();cancelled=true;java.lang.Process p=active;if(p!=null)p.destroyForcibly();worker.shutdownNow();timer.shutdownNow();uiHandler.removeCallbacks(meterTick);super.onDestroy();}
}
