package fi.ghost.androidengine;

import android.content.Context;
import android.graphics.*;
import android.view.*;
import java.util.*;

// Real 3D ellipsoid meshes, perspective projection and depth-sorted triangles.
// Local CPU renderer: no textures, native inference or GPU model allocations.
final class AvatarView extends View {
    interface TouchListener {void touch(String region,float x,float y,float pressure);}
    private static final class V {final float x,y,z;V(float X,float Y,float Z){x=X;y=Y;z=Z;}}
    private static final class Face {final V a,b,c;final String region;final int color;Face(V a,V b,V c,String r,int co){this.a=a;this.b=b;this.c=c;region=r;color=co;}}
    private static final class Projected {final float[] xy;final float depth;final String region;final int color;Projected(float[] p,float d,String r,int co){xy=p;depth=d;region=r;color=co;}}
    private final Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Path path=new Path();
    private final ArrayList<Face> mesh=new ArrayList<>();
    private final ArrayList<Projected> rendered=new ArrayList<>();
    private final ScaleGestureDetector scale;
    private AvatarState state=AvatarState.DEFAULT;
    private TouchListener listener;
    private float yaw=0,zoom=1,panX=0,panY=0,lastX,lastY,downX,downY;
    private boolean dragged, enabledTouch=true,speaking;
    AvatarView(Context c){
        super(c);setContentDescription("Three-dimensional avatar. Drag to rotate, pinch to zoom, tap a body region.");
        setFocusable(true);setClickable(true);
        scale=new ScaleGestureDetector(c,new ScaleGestureDetector.SimpleOnScaleGestureListener(){
            @Override public boolean onScale(ScaleGestureDetector d){
                float old=zoom;zoom=Math.max(0.75f,Math.min(4f,zoom*d.getScaleFactor()));
                float cx=getWidth()/2f,cy=getHeight()/2f;
                panX=d.getFocusX()-cx-(d.getFocusX()-cx-panX)*zoom/old;
                panY=d.getFocusY()-cy-(d.getFocusY()-cy-panY)*zoom/old;
                panX=Math.max(-getWidth()*2,Math.min(getWidth()*2,panX));panY=Math.max(-getHeight()*2,Math.min(getHeight()*2,panY));
                dragged=true;invalidate();return true;
            }
        });
        rebuild();
    }
    void setListener(TouchListener l){listener=l;}
    void setTouchEnabled(boolean b){enabledTouch=b;if(!b)cancelContact();}
    interface HoldListener { void released(String region,long millis); }
    HoldListener holdListener;
    private String invitation;
    private boolean pending,holding;
    private float hx,hy,radius;
    private long began;
    private final Runnable engage=()->{
        if(!pending||!enabledTouch||invitation==null)return;
        holding=true;
        performHapticFeedback(HapticFeedbackConstants.LONG_PRESS);
        invalidate();
    };
    void invite(String target){
        cancelContact();invitation=target;radius=0;invalidate();
    }
    private void cancelContact(){
        removeCallbacks(engage);
        if(pending){dragged=true;pending=holding=false;invalidate();}
    }
    private void drawInvitation(Canvas c){
        radius=0;
        if(invitation==null||gesture!=MotionPose.Gesture.STILL)return;
        RectF bounds=new RectF(Float.MAX_VALUE,Float.MAX_VALUE,-Float.MAX_VALUE,-Float.MAX_VALUE);
        for(Projected t:rendered)if(invitation.equals(t.region))
            for(int i=0;i<6;i+=2)bounds.union(t.xy[i],t.xy[i+1]);
        if(bounds.isEmpty())return;
        hx=bounds.centerX();hy=bounds.centerY();
        float dp=getResources().getDisplayMetrics().density;
        radius=Math.max(24*dp,Math.max(bounds.width(),bounds.height())*.55f);
        p.setColor(holding?0x5548ffde:0x33c887ff);c.drawCircle(hx,hy,radius,p);
        p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(2*dp);
        p.setColor(holding?0xff48ffde:0xffdfbaff);c.drawCircle(hx,hy,radius,p);
        p.setStyle(Paint.Style.FILL);p.setTextSize(14*dp);
        c.drawText(holding?"Holding · "+invitation:"Hold · "+invitation,10*dp,50*dp,p);
    }
    @Override protected void onDetachedFromWindow(){invite(null);super.onDetachedFromWindow();}
    void setAvatarState(AvatarState s){state=s;rebuild();invalidate();}
    void setSpeaking(boolean b){speaking=b;rebuild();invalidate();}
    void resetCamera(){yaw=0;zoom=1;panX=panY=0;invalidate();}
    private V point(float x,float y,float z,float rx,float ry,float rz,double lat,double lon){
        return new V(x+rx*(float)(Math.cos(lat)*Math.cos(lon)),y+ry*(float)Math.sin(lat),z+rz*(float)(Math.cos(lat)*Math.sin(lon)));
    }
    private void ellipsoid(String region,float x,float y,float z,float rx,float ry,float rz,int co){
        final int n=10,m=6;
        for(int i=0;i<m;i++)for(int j=0;j<n;j++){
            double a=-Math.PI/2+Math.PI*i/m,b=-Math.PI/2+Math.PI*(i+1)/m,c=2*Math.PI*j/n,d=2*Math.PI*(j+1)/n;
            V v=point(x,y,z,rx,ry,rz,a,c),w=point(x,y,z,rx,ry,rz,b,c),u=point(x,y,z,rx,ry,rz,b,d),t=point(x,y,z,rx,ry,rz,a,d);
            mesh.add(new Face(v,w,u,region,co));mesh.add(new Face(v,u,t,region,co));
        }
    }
    private void rebuild(){
        mesh.clear();
        int shell=state.style.equals("teal")?0xff318f90:state.style.equals("violet")?0xff7963aa:state.style.equals("amber")?0xffb47738:0xff9aaab8;
        int skin=0xffce997f,dark=0xff292239,hair=0xff3d293d;
        new BodyMesh((region,color,a,b,c)->mesh.add(new Face(
            new V(a[0],a[1],a[2]),new V(b[0],b[1],b[2]),new V(c[0],c[1],c[2]),region,color
        ))).build(shell,skin,dark,hair);
        for(int side:new int[]{-1,1}){
            float eyeHeight=state.expression.equals("curious")?.019f:state.expression.equals("concerned")?.009f:.014f;
            ellipsoid("face",side*.067f,1.71f,.18f,.035f,eyeHeight,.012f,0xfffcf1ec);
            ellipsoid("face",side*.067f,1.71f,.191f,.012f,eyeHeight,.006f,dark);
            ellipsoid("face",side*.068f,1.75f,.181f,.041f,.006f,.009f,hair);
        }
        ellipsoid("face",0,1.572f,.18f,.051f,speaking?.023f:.009f,.01f,0xff943e52);
        if(state.expression.equals("smile"))for(int side:new int[]{-1,1})ellipsoid("face",side*.045f,1.579f,.171f,.015f,.007f,.009f,0xff943e52);
    }
    private MotionPose.Gesture gesture=MotionPose.Gesture.STILL;
    private long started;
    private final float[] xyz=new float[3];
    private float ca,sa;
    void play(MotionPose.Gesture g){
        gesture=g;started=android.os.SystemClock.uptimeMillis();invalidate();
    }
    void stopMotion(){invite(null);play(MotionPose.Gesture.STILL);}
    private V rotate(V v,MotionPose.Joint joint){
        xyz[0]=v.x;xyz[1]=v.y;xyz[2]=v.z;
        if(joint!=null)joint.apply(xyz);
        return new V(xyz[0]*ca+xyz[2]*sa,xyz[1],xyz[2]*ca-xyz[0]*sa);
    }
    private float[] project(V v){float k=Math.min(getWidth()/2.95f,getHeight()/5.05f)*zoom*5f/(5f-v.z);return new float[]{getWidth()/2f+panX+v.x*k,getHeight()/2f+panY-v.y*k};}
    private static float cross(V a,V b,V c){return (b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);}
    private int shade(int col,V a,V b,V c){
        float ux=b.x-a.x,uy=b.y-a.y,uz=b.z-a.z,vx=c.x-a.x,vy=c.y-a.y,vz=c.z-a.z;
        float nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=ux*vy-uy*vx;
        double len=Math.sqrt(nx*nx+ny*ny+nz*nz);
        float k=len==0?.7f:(float)(.45+.55*Math.abs((nx*.28+ny*.50+nz*.82)/len));
        return Color.rgb((int)(Color.red(col)*k),(int)(Color.green(col)*k),(int)(Color.blue(col)*k));
    }
    @Override protected void onDraw(Canvas c){
        super.onDraw(c);c.drawColor(0xff100c20);rendered.clear();
        int duration=MotionPose.duration(gesture);
        long elapsed=android.os.SystemClock.uptimeMillis()-started;
        if(elapsed>=duration)gesture=MotionPose.Gesture.STILL;
        MotionPose pose=gesture==MotionPose.Gesture.STILL?null:new MotionPose(gesture,elapsed/(double)duration);
        if(pose!=null)postInvalidateDelayed(40);
        ca=(float)Math.cos(Math.toRadians(yaw));sa=(float)Math.sin(Math.toRadians(yaw));
        for(Face f:mesh){
            MotionPose.Joint joint=pose==null?null:pose.joint(f.region);
            V a=rotate(f.a,joint),b=rotate(f.b,joint),d=rotate(f.c,joint);
            if(Math.abs(cross(a,b,d))<.000001f)continue;
            float[] x=project(a),y=project(b),z=project(d);
            rendered.add(new Projected(new float[]{x[0],x[1],y[0],y[1],z[0],z[1]},(a.z+b.z+d.z)/3,f.region,shade(f.color,a,b,d)));
        }
        rendered.sort(Comparator.comparingDouble(t->t.depth));
        for(Projected t:rendered){float[] q=t.xy;path.reset();path.moveTo(q[0],q[1]);path.lineTo(q[2],q[3]);path.lineTo(q[4],q[5]);path.close();p.setColor(t.color);c.drawPath(path,p);}
        drawInvitation(c);
    }
    private static float side(float x,float y,float ax,float ay,float bx,float by){return (x-bx)*(ay-by)-(ax-bx)*(y-by);}
    private String hit(float x,float y){
        for(int i=rendered.size()-1;i>=0;i--){
            Projected t=rendered.get(i);float[] q=t.xy;
            float a=side(x,y,q[0],q[1],q[2],q[3]),b=side(x,y,q[2],q[3],q[4],q[5]),c=side(x,y,q[4],q[5],q[0],q[1]);
            if(!((a<0||b<0||c<0)&&(a>0||b>0||c>0)))return t.region;
        }return null;
    }
    @Override public boolean performClick(){return super.performClick();}
    @Override public boolean onTouchEvent(android.view.MotionEvent e){
        scale.onTouchEvent(e);
        switch(e.getActionMasked()){
            case MotionEvent.ACTION_DOWN:downX=lastX=e.getX();downY=lastY=e.getY();dragged=false;
                if(enabledTouch&&radius>0&&Math.hypot(downX-hx,downY-hy)<=radius){
                    pending=true;began=e.getEventTime();postDelayed(engage,350);
                }
                return true;
            case MotionEvent.ACTION_POINTER_DOWN:cancelContact();dragged=true;return true;
            case MotionEvent.ACTION_MOVE:
                if(pending){
                    if(Math.hypot(e.getX()-hx,e.getY()-hy)<=radius)return true;
                    cancelContact();return true;
                }
                if(!scale.isInProgress()&&e.getPointerCount()==1){
                    if(Math.hypot(e.getX()-downX,e.getY()-downY)>12)dragged=true;
                    if(dragged){yaw=(yaw+(e.getX()-lastX)*.5f)%360;panY=Math.max(-getHeight()*2,Math.min(getHeight()*2,panY+e.getY()-lastY));invalidate();}
                    lastX=e.getX();lastY=e.getY();
                }return true;
            case MotionEvent.ACTION_POINTER_UP:dragged=true;int remain=e.getActionIndex()==0?1:0;lastX=e.getX(remain);lastY=e.getY(remain);return true;
            case MotionEvent.ACTION_UP:
                if(pending){
                    String target=invitation;
                    boolean done=holding&&Math.hypot(e.getX()-hx,e.getY()-hy)<=radius;
                    cancelContact();
                    if(done&&holdListener!=null){invite(null);holdListener.released(target,e.getEventTime()-began);}
                    return true;
                }
                if(!dragged&&!scale.isInProgress()){performClick();String region=hit(e.getX(),e.getY());if(enabledTouch&&region!=null&&listener!=null)listener.touch(region,e.getX()/getWidth(),e.getY()/getHeight(),e.getPressure());}return true;
            case MotionEvent.ACTION_CANCEL:cancelContact();dragged=true;return true;
        }return true;
    }
}
