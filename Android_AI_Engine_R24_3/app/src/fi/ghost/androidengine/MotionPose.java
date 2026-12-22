package fi.ghost.androidengine;

import java.util.Locale;
import java.util.regex.*;

final class MotionPose {
    enum Gesture { STILL, WAVE, NOD, SHAKE, TILT, BOW, LEFT, RIGHT }
    static final String REQUEST="\nChoose your own gesture. Start with one line MOVE: WAVE, NOD, SHAKE, TILT, BOW, LEFT, RIGHT or STILL (one word after MOVE:). Optionally invite a hold on a separate line HOLD: RIGHT HAND (or LEFT HAND, LEFT FOREARM, RIGHT FOREARM, HEAD, NONE). Then answer briefly on a new line.";
    private static final Pattern COMMAND=Pattern.compile("(?im)^[ \\t]*MOVE[ \\t]*:?[ \\t]+(WAVE|NOD|SHAKE|TILT|BOW|LEFT|RIGHT|STILL)[.!]?[ \\t]*$");
    static final String ASK="Would you like me to hold your hand or touch another spot? Choose one option yourself. Reply with just HOLD: LEFT HAND, HOLD: RIGHT HAND, HOLD: LEFT FOREARM, HOLD: RIGHT FOREARM, HOLD: HEAD or HOLD: NONE.";
    private static final Pattern INVITE=Pattern.compile("(?im)^[ \\t]*HOLD[ \\t]*:[ \\t]*((?:LEFT|RIGHT) (?:HAND|FOREARM)|HEAD|NONE)[.!]?[ \\t]*$");
    static final class Reply {
        final Gesture gesture;
        final String text,hold;
        Reply(String raw){
            Matcher m=COMMAND.matcher(raw);
            gesture=m.find()?Gesture.valueOf(m.group(1).toUpperCase(Locale.ROOT)):Gesture.STILL;
            Matcher h=INVITE.matcher(m.replaceAll(""));
            String first=h.find()?h.group(1).toLowerCase(Locale.ROOT):null;
            hold=first==null||"none".equals(first)||h.find()?null:first;
            text=h.replaceAll("").trim();
        }
        String display(){
            if(!text.isEmpty())return text;
            return hold!=null?"[Hold · "+hold+"]":gesture==Gesture.STILL?"[No invitation]":"["+gesture.name()+"]";
        }
    }
    static int duration(Gesture g){
        return g==Gesture.STILL?0:g==Gesture.WAVE?2400:g==Gesture.BOW?1900:1550;
    }
    // A rigid transform for each joint. Each child acts in its parent's local space.
    static final class Joint {
        final Joint parent;
        final float px,py,pz,co,si;
        final int axis;
        Joint(Joint parent,int axis,float x,float y,float z,double angle){
            this.parent=parent;this.axis=axis;px=x;py=y;pz=z;
            co=(float)Math.cos(angle);si=(float)Math.sin(angle);
        }
        void apply(float[] a){
            float x=a[0]-px,y=a[1]-py,z=a[2]-pz;
            if(axis==0){a[1]=py+y*co-z*si;a[2]=pz+y*si+z*co;}
            if(axis==1){a[0]=px+x*co+z*si;a[2]=pz+z*co-x*si;}
            if(axis==2){a[0]=px+x*co-y*si;a[1]=py+y*co+x*si;}
            if(parent!=null)parent.apply(a);
        }
    }
    final Joint torso,head,arm,forearm;
    MotionPose(Gesture g,double t){
        t=Math.min(1,Math.max(0,t));
        double k=Math.sin(Math.PI*t);k*=k;
        double pulse=Math.sin(4*Math.PI*t)*k;
        double turn=(g==Gesture.LEFT?1:g==Gesture.RIGHT?-1:0)*.64*k;
        torso=new Joint(new Joint(null,1,0,.24f,0,turn),0,0,.24f,0,g==Gesture.BOW?.54*k:0);
        head=new Joint(new Joint(new Joint(torso,0,0,1.44f,0,g==Gesture.NOD?.39*pulse:0),
            1,0,1.69f,0,g==Gesture.SHAKE?.51*pulse:turn*.56),2,0,1.44f,0,g==Gesture.TILT?.32*k:0);
        double raise=Math.min(1,Math.min(t,1-t)/.31);
        raise=raise*raise*(3-2*raise);
        arm=new Joint(torso,2,-.375f,1.192f,0,g==Gesture.WAVE?-1.90*raise:0);
        forearm=new Joint(arm,2,-.477f,.66f,-.017f,g==Gesture.WAVE?(-1.27+.38*Math.sin(6*Math.PI*t))*raise:0);
    }
    Joint joint(String region){
        switch(region){
            case "face":case "head":return head;
            case "right upper arm":return arm;
            case "right hand":case "right forearm":return forearm;
            case "neck":case "chest":case "abdomen":case "right shoulder":case "left shoulder":
            case "left upper arm":case "left hand":case "left forearm":return torso;
            default:return null;
        }
    }
}
