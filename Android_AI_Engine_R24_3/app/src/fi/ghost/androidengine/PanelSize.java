package fi.ghost.androidengine;

final class PanelSize {
    static float clamp(float value){
        return Float.isNaN(value)?0f:Math.max(-1f,Math.min(1f,value));
    }
    static int interpolate(int min,int normal,int max,float amount){
        max=Math.max(1,max);
        min=Math.min(min,max);
        normal=Math.min(max,Math.max(min,normal));
        return normal+Math.round(clamp(amount)*(amount<0?normal-min:max-normal));
    }
    static float resize(float start,float delta,float range){
        return clamp(start+delta/Math.max(1f,range));
    }
}
