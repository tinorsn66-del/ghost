package fi.ghost.androidengine;
public final class PanelTest {
    public static void main(String[] args){
        for(int max=1;max<=2400;max++){
            int last=0;
            for(int i=-100;i<=100;i++){
                int n=PanelSize.interpolate(128,205,max,i/100f);
                if(n<last||n<=0||n>max)throw new AssertionError();
                last=n;
            }
            if(last!=max)throw new AssertionError();
        }
        if(PanelSize.resize(0,200,100)!=1||PanelSize.resize(0,-200,100)!=-1||
           PanelSize.interpolate(76,186,800,0)!=186)throw new AssertionError();
        System.out.println("PANEL_SIZE_PASS");
    }
}
