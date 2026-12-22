package fi.ghost.androidengine;

import android.content.ContentValues;
import android.content.Context;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import android.database.sqlite.SQLiteOpenHelper;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

final class MemoryStore extends SQLiteOpenHelper {
    static final class Event {
        final long id,time;final String kind,prompt,reply,image,detail;
        Event(long id,long time,String kind,String prompt,String reply,String image,String detail){
            this.id=id;this.time=time;this.kind=kind;this.prompt=prompt;this.reply=reply;this.image=image;this.detail=detail;
        }
    }
    MemoryStore(Context c,String name){super(c,name,null,1);}
    @Override public void onCreate(SQLiteDatabase d){
        d.execSQL("CREATE TABLE identity (id INTEGER PRIMARY KEY CHECK(id=1), uuid TEXT NOT NULL)");
        d.execSQL("CREATE TABLE events (id INTEGER PRIMARY KEY AUTOINCREMENT, ts INTEGER NOT NULL, kind TEXT NOT NULL, prompt TEXT NOT NULL, reply TEXT NOT NULL, image TEXT NOT NULL, detail TEXT NOT NULL)");
        ContentValues v=new ContentValues();v.put("id",1);v.put("uuid",UUID.randomUUID().toString());d.insertOrThrow("identity",null,v);
    }
    @Override public void onUpgrade(SQLiteDatabase d,int oldV,int newV){throw new IllegalStateException("Unsupported memory schema migration");}
    String identity(){
        try(Cursor c=getReadableDatabase().rawQuery("SELECT uuid FROM identity WHERE id=1",null)){
            if(!c.moveToFirst())throw new IllegalStateException("Missing identity");return c.getString(0);
        }
    }
    long add(String kind,String q,String answer,String image,String detail){
        if(!Arrays.asList("chat","vision","generated").contains(kind)||q.trim().isEmpty()||answer.trim().isEmpty())throw new IllegalArgumentException("Invalid memory event");
        ContentValues v=new ContentValues();v.put("ts",System.currentTimeMillis());v.put("kind",kind);v.put("prompt",q);v.put("reply",answer);v.put("image",image);v.put("detail",detail);
        return getWritableDatabase().insertOrThrow("events",null,v);
    }
    List<Event> recent(int limit){
        ArrayList<Event> a=new ArrayList<>();
        try(Cursor c=getReadableDatabase().query("events",null,null,null,null,null,"id DESC",Integer.toString(limit))){
            while(c.moveToNext())a.add(new Event(c.getLong(0),c.getLong(1),c.getString(2),c.getString(3),c.getString(4),c.getString(5),c.getString(6)));
        }return a;
    }
    long count(){try(Cursor c=getReadableDatabase().rawQuery("SELECT count(*) FROM events",null)){c.moveToFirst();return c.getLong(0);}}
    void clear(){getWritableDatabase().delete("events",null,null);}
    private static Set<String> words(String text){
        Set<String> s=new HashSet<>();
        for(String w:text.toLowerCase(Locale.ROOT).split("[^\\p{L}\\p{N}]+"))
            if(w.length()>=4&&!Arrays.asList("what","which","where","when","this","that","with","from","have","your","about","does","tell","could","would","please","remember","were","there","their","some","more").contains(w))s.add(w);
        return s;
    }
    static List<Event> choose(List<Event> recent,String query){
        // Most recent complete turns, plus keyword retrieval from a bounded search window.
        Set<String> q=words(query);ArrayList<Event> result=new ArrayList<>();
        if(!recent.isEmpty())result.add(recent.get(0));
        ArrayList<Event> older=new ArrayList<>();
        for(int i=4;i<recent.size();i++)older.add(recent.get(i));
        older.sort((a,b)->{
            int x=score(a,q),y=score(b,q);return x==y?Long.compare(b.id,a.id):Integer.compare(y,x);
        });
        int relevant=0;
        for(Event e:older){if(score(e,q)<=0||relevant==2)break;result.add(e);relevant++;}
        for(Event e:recent){if(result.size()>=10)break;if(!result.contains(e))result.add(e);}
        return result;
    }
    private static int score(Event e,Set<String> q){
        Set<String> w=words(e.prompt+" "+e.reply);w.retainAll(q);return w.size();
    }
    private static byte[] limit(String x){
        byte[] all=x.getBytes(StandardCharsets.UTF_8);if(all.length<=4096)return all;
        int n=4096;while(n>0&&(all[n]&0xc0)==0x80)n--;return Arrays.copyOf(all,n);
    }
    private static void field(DataOutputStream o,String s)throws IOException{byte[] b=limit(s);o.writeInt(b.length);o.write(b);}
    static void writeContext(File output,List<Event> source,String q)throws IOException{
        List<Event> selected=choose(source,q);
        try(DataOutputStream o=new DataOutputStream(new BufferedOutputStream(new FileOutputStream(output)))){
            o.writeInt(0x5232314d);o.writeInt(selected.size());
            for(Event e:selected){
                o.writeLong(e.id);
                if(e.kind.equals("generated")){
                    field(o,"Image generation request: "+e.prompt);
                    field(o,"Image file was generated locally. "+e.detail+" The actual contents have not been independently described.");
                }else if(e.kind.equals("vision")){
                    field(o,"Question about a previously seen image: "+e.prompt);
                    field(o,"Recorded image description: "+e.reply);
                }else{field(o,e.prompt);field(o,e.reply);}
            }
        }
    }
}
