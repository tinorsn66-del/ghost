package fi.ghost.androidengine;

import android.content.Context;
import android.content.Intent;
import android.os.Build;
import android.os.Bundle;
import android.speech.*;
import android.speech.tts.*;
import java.util.*;

final class LocalVoice {
    interface Listener {
        void status(String text);
        void heard(String text);
        void listening(boolean active);
        void speaking(boolean active);
    }
    private final Context context;
    private final Listener listener;
    private TextToSpeech tts;
    private SpeechRecognizer recognizer;
    private boolean ready, closed, listening;
    private int generation;
    LocalVoice(Context c, Listener l){
        context=c;listener=l;
        tts=new TextToSpeech(c, result->{
            if(closed)return;
            ready=result==TextToSpeech.SUCCESS;
            if(ready)tts.setOnUtteranceProgressListener(new UtteranceProgressListener(){
                public void onStart(String s){listener.speaking(true);}
                public void onDone(String s){listener.speaking(false);}
                public void onError(String s){listener.speaking(false);}
            });
        });
    }
    void speak(String text){
        if(!ready||closed){listener.status("Local speech engine unavailable");return;}
        Set<Voice> voices=tts.getVoices();
        Voice chosen=null;
        if(voices!=null)for(Voice v:voices){
            if(v.isNetworkConnectionRequired()||!v.getLocale().getLanguage().equals("en"))continue;
            if(v.getFeatures()!=null&&v.getFeatures().contains(TextToSpeech.Engine.KEY_FEATURE_NOT_INSTALLED))continue;
            if(chosen==null||v.getQuality()>chosen.getQuality())chosen=v;
        }
        if(chosen==null){listener.status("Install an offline English TTS voice first");return;}
        if(tts.setVoice(chosen)!=TextToSpeech.SUCCESS){listener.status("Offline TTS voice unavailable");return;}
        if(tts.speak(text,TextToSpeech.QUEUE_FLUSH,null,"reply-"+System.nanoTime())!=TextToSpeech.SUCCESS)
            listener.status("Speech output failed");
    }
    void listen(){
        if(closed||listening)return;
        if(Build.VERSION.SDK_INT<31||!SpeechRecognizer.isOnDeviceRecognitionAvailable(context)){
            listener.status("On-device speech recognition unavailable; use keyboard");return;
        }
        stopListening();stopSpeech();
        final int g=++generation;
        try{
            recognizer=SpeechRecognizer.createOnDeviceSpeechRecognizer(context);
            recognizer.setRecognitionListener(new RecognitionListener(){
                private boolean valid(){return !closed&&g==generation;}
                public void onReadyForSpeech(Bundle p){if(valid())listener.status("Listening locally…");}
                public void onBeginningOfSpeech(){}
                public void onRmsChanged(float v){}
                public void onBufferReceived(byte[] b){}
                public void onEndOfSpeech(){if(valid())listener.status("Transcribing locally…");}
                public void onError(int e){if(valid()){stopListening();listener.status("Local speech error "+e);}}
                public void onResults(Bundle b){if(!valid())return;ArrayList<String> r=b.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION);stopListening();if(r!=null&&!r.isEmpty())listener.heard(r.get(0));else listener.status("No words recognized");}
                public void onPartialResults(Bundle b){}
                public void onEvent(int e,Bundle b){}
            });
            Intent i=new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
            i.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL,RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
            i.putExtra(RecognizerIntent.EXTRA_LANGUAGE,"en-US");
            i.putExtra(RecognizerIntent.EXTRA_PREFER_OFFLINE,true);
            i.putExtra(RecognizerIntent.EXTRA_MAX_RESULTS,1);
            listening=true;listener.listening(true);recognizer.startListening(i);
        }catch(Exception e){stopListening();listener.status("On-device speech not available: "+e.getMessage());}
    }
    boolean isListening(){return listening;}
    void stopListening(){
        ++generation;listening=false;
        if(recognizer!=null){recognizer.cancel();recognizer.destroy();recognizer=null;}
        listener.listening(false);
    }
    void stopSpeech(){if(tts!=null)tts.stop();listener.speaking(false);}
    void close(){closed=true;stopListening();stopSpeech();if(tts!=null){tts.shutdown();tts=null;}}
}
