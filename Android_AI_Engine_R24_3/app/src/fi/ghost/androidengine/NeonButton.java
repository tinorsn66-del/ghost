package fi.ghost.androidengine;
import android.content.Context;
import android.graphics.*;
import android.graphics.drawable.GradientDrawable;
import android.widget.Button;
final class NeonButton extends Button {
    private String glyph;
    private final Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Path path=new Path();
    NeonButton(Context c,String symbol,String label){
        super(c);glyph=symbol;setText("");setContentDescription(label);setAllCaps(false);
        setPadding(0,0,0,0);setMinWidth(0);setMinimumWidth(0);setMinHeight(0);setMinimumHeight(0);
        setBackgroundTintList(null);
        GradientDrawable bg=new GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM,new int[]{0xff39264e,0xff1a112b});
        float d=getResources().getDisplayMetrics().density;bg.setCornerRadius(15*d);bg.setStroke(Math.max(1,(int)d),0xffa767d8);setBackground(bg);
    }
    void symbol(String value,String description){glyph=value;setContentDescription(description);invalidate();}
    private void line(Canvas c,float... xy){path.reset();path.moveTo(xy[0],xy[1]);for(int i=2;i<xy.length;i+=2)path.lineTo(xy[i],xy[i+1]);c.drawPath(path,p);}
    @Override protected void onDraw(Canvas c){
        super.onDraw(c);p.setColor(isEnabled()?0xfff0d7ff:0xff7b7188);p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(1.7f);p.setStrokeCap(Paint.Cap.ROUND);p.setStrokeJoin(Paint.Join.ROUND);
        float s=Math.min(getWidth(),getHeight())*.57f/24f;c.save();c.translate((getWidth()-24*s)/2,(getHeight()-24*s)/2);c.scale(s,s);
        switch(glyph){
            case "chat":c.drawRoundRect(2,3,22,18,5,5,p);line(c,7,18,5,22,12,18);for(int x=7;x<=17;x+=5)c.drawCircle(x,10.5f,.6f,p);break;
            case "mic":c.drawRoundRect(8,2,16,15,4,4,p);c.drawArc(4,5,20,19,0,180,false,p);line(c,12,19,12,23);line(c,8,23,16,23);break;
            case "camera":line(c,2,6,7,6,9,3,15,3,17,6,22,6,22,21,2,21,2,6);c.drawCircle(12,13,4.2f,p);break;
            case "image":c.drawRoundRect(2,3,22,21,3,3,p);c.drawCircle(8,8,2,p);line(c,3,18,9,12,13,16,17,11,22,16);break;
            case "cube":line(c,12,2,22,7,22,17,12,22,2,17,2,7,12,2,12,12,22,7);line(c,2,7,12,12,12,22);break;
            case "more":for(int x=5;x<=19;x+=7)c.drawCircle(x,12,1.3f,p);break;
            case "send":line(c,3,3,22,12,3,21,7,12,3,3);line(c,7,12,22,12);break;
            case "stop":c.drawRoundRect(4,4,20,20,2,2,p);break;
            default:line(c,4,4,20,20);line(c,20,4,4,20);
        }
        c.restore();
    }
}
