package fi.ghost.androidengine;
public final class MotionTest {
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args){
        MotionPose.Reply r=new MotionPose.Reply("MOVE: WAVE\nHello!");
        check(r.gesture==MotionPose.Gesture.WAVE&&r.text.equals("Hello!"));
        check(new MotionPose.Reply("I can MOVE: WAVE").gesture==MotionPose.Gesture.STILL);
        check(new MotionPose.Reply("MOVE: RANDOM").gesture==MotionPose.Gesture.STILL);
        for(String target:new String[]{"left hand","right hand","left forearm","right forearm","head"}){
            r=new MotionPose.Reply("MOVE: NOD\nHOLD: "+target+"\nSure!");
            check(target.equals(r.hold)&&r.gesture==MotionPose.Gesture.NOD&&"Sure!".equals(r.text));
        }
        for(String t:new String[]{"HOLD: NONE","HOLD: UNKNOWN","I say HOLD: HEAD","HOLD: HEAD\nHOLD: NONE"})
            check(new MotionPose.Reply(t).hold==null);
        int[] count={0};
        new BodyMesh((region,color,a,b,c)->{
            count[0]++;
            for(float[] v:new float[][]{a,b,c})for(float f:v)check(Float.isFinite(f));
        }).build(1,2,3,4);
        for(MotionPose.Gesture g:MotionPose.Gesture.values()){
            for(int i=0;i<=100;i++){
                MotionPose p=new MotionPose(g,i/100.0);
                float[] a={-.477f,.66f,-.017f},b=a.clone();
                p.arm.apply(a);p.forearm.apply(b);
                for(int j=0;j<3;j++)check(Math.abs(a[j]-b[j])<.00001);
                float[] hand={-.52f,-.05f,.07f},start=hand.clone();
                p.forearm.apply(hand);
                if(i==0||i==100)for(int j=0;j<3;j++)check(Math.abs(hand[j]-start[j])<.00001);
                if(i==50&&g==MotionPose.Gesture.WAVE)check(hand[1]>1.45f);
            }
        }
        System.out.println("MOTION_PASS triangles="+count[0]);
    }
}
