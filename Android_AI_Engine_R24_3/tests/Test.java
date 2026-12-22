package fi.ghost.androidengine;
public final class Test {
    public static void main(String[] args) {
        AvatarState a=AvatarState.parse("AVATAR teal smile");
        if(a==null||!a.style.equals("teal")||!a.expression.equals("smile"))throw new AssertionError();
        AvatarState b=AvatarState.parse("AVATAR: Silver",a);
        if(b==null||!b.style.equals("silver")||!b.expression.equals("smile"))throw new AssertionError();
        if(AvatarState.parse("AVATAR red smile")==null && AvatarState.parse("AVATAR teal angry")==null &&
           AvatarState.parse("please AVATAR teal smile")==null && AvatarState.parse("AVATAR teal smile extra")==null &&
           AvatarState.strip("Hello\nAVATAR: Silver").equals("Hello"))System.out.println("R24_1_AVATAR_COMMAND_PASS");
        else throw new AssertionError();
    }
}
