package fi.ghost.androidengine;

import android.content.Context;
import android.content.SharedPreferences;
import android.text.Layout;
import android.view.MotionEvent;
import android.view.ViewParent;
import android.widget.FrameLayout;
import android.widget.ScrollView;
import android.widget.TextView;

final class ChatPanel extends ScrollView {
    private final SharedPreferences prefs;
    private float amount,initial,span;
    private int widthAvailable,heightAvailable;
    private boolean captured,scaling;
    ChatPanel(Context c){
        super(c);
        prefs=c.getSharedPreferences("chat_panel",Context.MODE_PRIVATE);
        amount=PanelSize.clamp(prefs.getFloat("amount",0f));
        setMotionEventSplittingEnabled(false);
        setVerticalScrollBarEnabled(true);
    }
    private int dp(int value){return Math.round(value*getResources().getDisplayMetrics().density);}
    void fit(int w,int h){
        if(w<=0||h<=0)return;
        widthAvailable=w;heightAvailable=h;
        FrameLayout.LayoutParams lp=(FrameLayout.LayoutParams)getLayoutParams();
        int maxW=w-lp.leftMargin-lp.rightMargin;
        int maxH=h-lp.bottomMargin-Math.min(dp(58),h/4);
        int nw=PanelSize.interpolate(dp(128),Math.min(dp(280),Math.round(w*.52f)),maxW,amount);
        int nh=PanelSize.interpolate(dp(76),Math.min(dp(186),Math.round(h*.36f)),maxH,amount);
        if(nw!=lp.width||nh!=lp.height){lp.width=nw;lp.height=nh;setLayoutParams(lp);}
    }
    private float span(MotionEvent e){
        return (float)Math.hypot(e.getX(1)-e.getX(0),e.getY(1)-e.getY(0));
    }
    @Override public boolean dispatchTouchEvent(MotionEvent e){
        int action=e.getActionMasked();
        if(action==MotionEvent.ACTION_DOWN){captured=false;scaling=false;}
        if(action==MotionEvent.ACTION_POINTER_DOWN&&e.getPointerCount()==2){
            if(!captured){
                MotionEvent cancel=MotionEvent.obtain(e);
                cancel.setAction(MotionEvent.ACTION_CANCEL);
                super.dispatchTouchEvent(cancel);cancel.recycle();
            }
            captured=true;scaling=true;initial=amount;span=span(e);
            ViewParent parent=getParent();
            if(parent!=null)parent.requestDisallowInterceptTouchEvent(true);
            return true;
        }
        if(!captured){
            boolean consumed=super.dispatchTouchEvent(e);
            return consumed||action==MotionEvent.ACTION_DOWN;
        }
        if(action==MotionEvent.ACTION_MOVE&&scaling&&e.getPointerCount()==2){
            float delta=span(e)-span;
            float range=Math.max(dp(86),Math.min(dp(165),Math.min(widthAvailable,heightAvailable)*.35f));
            amount=PanelSize.resize(initial,delta,range);
            fit(widthAvailable,heightAvailable);
        }
        if(action==MotionEvent.ACTION_POINTER_UP||e.getPointerCount()>2)scaling=false;
        if(action==MotionEvent.ACTION_POINTER_UP||action==MotionEvent.ACTION_UP)
            prefs.edit().putFloat("amount",amount).apply();
        if(action==MotionEvent.ACTION_UP||action==MotionEvent.ACTION_CANCEL){
            captured=false;scaling=false;
            if(getParent()!=null)getParent().requestDisallowInterceptTouchEvent(false);
        }
        return true;
    }
    private boolean followEnd=true;
    private int anchor=-1,offset;
    @Override protected void onMeasure(int ws,int hs){
        if(getChildCount()>0&&getHeight()>0){
            TextView text=(TextView)getChildAt(0);
            Layout old=text.getLayout();
            followEnd=getScrollY()+getHeight()>=text.getHeight()-dp(6);
            anchor=-1;
            if(!followEnd&&old!=null){
                int y=Math.max(0,getScrollY()-text.getTotalPaddingTop());
                int line=old.getLineForVertical(y);
                anchor=old.getLineStart(line);
                offset=getScrollY()-old.getLineTop(line);
            }
        }
        super.onMeasure(ws,hs);
    }
    @Override protected void onLayout(boolean changed,int l,int t,int r,int b){
        super.onLayout(changed,l,t,r,b);
        if(!changed||getChildCount()==0)return;
        TextView text=(TextView)getChildAt(0);
        Layout layout=text.getLayout();
        if(followEnd)scrollTo(0,Math.max(0,text.getHeight()-getHeight()));
        else if(anchor>=0&&layout!=null)
            scrollTo(0,layout.getLineTop(layout.getLineForOffset(Math.min(anchor,text.length())))+offset);
    }
}
