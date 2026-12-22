package fi.ghost.androidengine;

import java.util.regex.*;
import java.util.Locale;
final class AvatarState {
    final String style, expression;
    AvatarState(String s,String e){style=s;expression=e;}
    static final AvatarState DEFAULT=new AvatarState("silver","neutral");
    private static final Pattern COMMAND=Pattern.compile("(?im)^[ \\t]*AVATAR[ \\t]*:?[ \\t]+(silver|teal|violet|amber)(?:[ \\t,]+(neutral|smile|curious|concerned))?[ \\t]*$");
    static AvatarState parse(String s){return parse(s,DEFAULT);}
    static AvatarState parse(String s,AvatarState current){
        Matcher m=COMMAND.matcher(s);
        if(!m.find())return null;
        return new AvatarState(m.group(1).toLowerCase(Locale.ROOT),m.group(2)==null?current.expression:m.group(2).toLowerCase(Locale.ROOT));
    }
    static String strip(String s){return COMMAND.matcher(s).replaceAll("").trim();}
}
