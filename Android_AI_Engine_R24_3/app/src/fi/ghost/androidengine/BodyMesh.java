package fi.ghost.androidengine;

// Y up, +Z toward the viewer. Units relative to a four-unit standing height.
final class BodyMesh {
    interface Sink {void triangle(String part,int color,float[] a,float[] b,float[] c);}
    private final Sink sink;
    BodyMesh(Sink sink){this.sink=sink;}
    // Each section is height, horizontal centre, depth centre, half width, half depth.
    private void loft(String part,int color,int sides,float... sections){
        float[][] prev=null;
        for(int i=0;i<sections.length;i+=5){
            float[][] ring=new float[sides][3];
            for(int j=0;j<sides;j++){
                double a=2*Math.PI*j/sides;
                ring[j][0]=sections[i+1]+sections[i+3]*(float)Math.cos(a);
                ring[j][1]=sections[i];
                ring[j][2]=sections[i+2]+sections[i+4]*(float)Math.sin(a);
            }
            if(prev!=null)for(int j=0;j<sides;j++){
                int k=(j+1)%sides;
                sink.triangle(part,color,prev[j],prev[k],ring[j]);
                sink.triangle(part,color,prev[k],ring[k],ring[j]);
            }
            prev=ring;
        }
    }
    void build(int coat,int skin,int pants,int hair){
        loft("head",skin,22,
            1.99f,0,-.02f,.01f,.01f,1.95f,0,-.02f,.125f,.14f,1.86f,0,0,.175f,.185f,
            1.74f,0,0,.18f,.195f,1.66f,0,.01f,.166f,.18f,1.57f,0,.025f,.135f,.156f,
            1.50f,0,.065f,.083f,.097f,1.475f,0,.09f,.016f,.035f);
        loft("face",skin,8,1.74f,0,.18f,.012f,.012f,1.64f,0,.197f,.03f,.037f,1.62f,0,.19f,.032f,.018f);
        loft("head",hair,20,2.025f,0,-.032f,.002f,.002f,1.984f,0,-.035f,.138f,.165f,
            1.91f,0,-.032f,.182f,.216f,1.835f,0,-.038f,.198f,.224f,
            1.77f,0,-.093f,.198f,.19f,1.52f,0,-.125f,.207f,.134f,
            1.27f,0,-.158f,.237f,.108f,1.18f,0,-.17f,.17f,.025f);
        loft("neck",skin,14,1.61f,0,0,.09f,.105f,1.405f,0,0,.094f,.097f,1.315f,0,0,.155f,.127f);
        loft("chest",coat,20,1.38f,0,0,.111f,.113f,1.325f,0,0,.20f,.145f,
            1.26f,0,0,.382f,.16f,1.14f,0,0,.36f,.188f,1.01f,0,.034f,.349f,.227f,
            .855f,0,.018f,.307f,.19f,.73f,0,0,.276f,.171f);
        loft("abdomen",coat,20,.73f,0,0,.276f,.171f,.575f,0,0,.241f,.155f,
            .42f,0,0,.262f,.176f,.29f,0,-.008f,.313f,.192f,.22f,0,-.015f,.33f,.203f);
        loft("hips",pants,20,.305f,0,-.008f,.317f,.197f,.22f,0,-.015f,.342f,.215f,
            .085f,0,-.028f,.372f,.235f,-.04f,0,-.02f,.363f,.22f,-.128f,0,-.01f,.29f,.162f,-.17f,0,0,.06f,.045f);
        for(int s:new int[]{-1,1}){
            String side=s<0?"right ":"left ";
            loft("head",hair,9,1.93f,s*.122f,-.015f,.029f,.065f,1.79f,s*.171f,.039f,.046f,.126f,
                1.59f,s*.186f,.029f,.041f,.111f,1.335f,s*.206f,-.016f,.052f,.082f,1.19f,s*.20f,-.018f,.007f,.018f);
            loft(side+"upper arm",coat,12,1.293f,s*.335f,0,.035f,.05f,1.245f,s*.374f,0,.104f,.131f,
                1.14f,s*.407f,0,.113f,.124f,.96f,s*.439f,-.015f,.094f,.1f,.72f,s*.47f,-.018f,.077f,.083f,.61f,s*.48f,-.017f,.073f,.072f);
            loft(side+"forearm",coat,12,.72f,s*.47f,-.018f,.074f,.082f,.61f,s*.48f,-.017f,.081f,.084f,
                .48f,s*.495f,0,.081f,.083f,.23f,s*.514f,.035f,.055f,.056f,.126f,s*.522f,.049f,.052f,.051f);
            loft(side+"hand",skin,10,.15f,s*.522f,.049f,.048f,.048f,.053f,s*.524f,.059f,.057f,.079f,-.054f,s*.518f,.073f,.043f,.075f);
            for(int finger=0;finger<4;finger++){
                float z=.018f+finger*.036f,end=-.225f+.017f*Math.abs(finger-2);
                loft(side+"hand",skin,6,-.04f,s*.518f,z,.036f,.017f,-.122f,s*.511f,z,.026f,.016f,end,s*.492f,z+.01f,.01f,.008f);
            }
            loft(side+"hand",skin,7,.068f,s*.51f,.11f,.032f,.039f,-.018f,s*.487f,.163f,.025f,.029f,-.073f,s*.466f,.178f,.009f,.01f);
            loft(side+"thigh",pants,14,.118f,s*.179f,-.023f,.18f,.216f,-.085f,s*.19f,-.024f,.174f,.212f,
                -.34f,s*.193f,-.012f,.162f,.174f,-.65f,s*.19f,.008f,.122f,.133f,-.88f,s*.18f,.026f,.102f,.114f,-.973f,s*.18f,.025f,.10f,.108f);
            loft(side+"shin",pants,14,-.94f,s*.18f,.025f,.101f,.11f,-1.052f,s*.182f,.004f,.097f,.103f,
                -1.237f,s*.19f,-.035f,.118f,.137f,-1.44f,s*.192f,-.046f,.098f,.109f,-1.745f,s*.195f,-.042f,.063f,.072f,-1.843f,s*.195f,-.037f,.067f,.077f);
            loft(side+"foot",coat,12,-1.754f,s*.195f,-.04f,.074f,.081f,-1.855f,s*.196f,.023f,.083f,.15f,
                -1.926f,s*.202f,.092f,.099f,.216f,-1.996f,s*.202f,.092f,.102f,.225f,-2f,s*.202f,.092f,.002f,.003f);
        }
    }
}
