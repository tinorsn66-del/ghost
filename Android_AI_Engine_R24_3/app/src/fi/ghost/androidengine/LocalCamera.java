package fi.ghost.androidengine;

import android.annotation.SuppressLint;
import android.content.Context;
import android.graphics.*;
import android.hardware.camera2.*;
import android.hardware.camera2.params.StreamConfigurationMap;
import android.media.Image;
import android.media.ImageReader;
import android.os.Handler;
import android.os.Looper;
import android.util.Size;
import android.view.Surface;
import java.nio.ByteBuffer;
import java.util.Collections;

final class LocalCamera {
    interface Listener {void captured(Bitmap bitmap);void failed(String reason);}
    private final CameraManager manager;
    private final Handler handler=new Handler(Looper.getMainLooper());
    private CameraDevice camera;
    private CameraCaptureSession session;
    private ImageReader reader;
    private Listener callback;
    private int generation;
    LocalCamera(Context c){manager=(CameraManager)c.getSystemService(Context.CAMERA_SERVICE);}
    boolean active(){return callback!=null;}
    void cancel(){
        ++generation;callback=null;
        if(session!=null){session.close();session=null;}
        if(camera!=null){camera.close();camera=null;}
        if(reader!=null){reader.close();reader=null;}
    }
    private void fail(int g,String s){if(g!=generation)return;Listener l=callback;cancel();if(l!=null)l.failed(s);}
    private void success(int g,Bitmap b){if(g!=generation){b.recycle();return;}Listener l=callback;cancel();if(l!=null)l.captured(b);}
    @SuppressLint("MissingPermission")
    void capture(boolean front,int rotation,Listener listener){
        cancel();callback=listener;final int g=++generation;
        try{
            String id=null;CameraCharacteristics ch=null;
            for(String s:manager.getCameraIdList()){
                CameraCharacteristics c=manager.getCameraCharacteristics(s);
                Integer facing=c.get(CameraCharacteristics.LENS_FACING);
                if(facing!=null&&facing==(front?CameraCharacteristics.LENS_FACING_FRONT:CameraCharacteristics.LENS_FACING_BACK)){id=s;ch=c;break;}
            }
            if(id==null||ch==null)throw new IllegalStateException("Selected camera unavailable");
            StreamConfigurationMap map=ch.get(CameraCharacteristics.SCALER_STREAM_CONFIGURATION_MAP);
            if(map==null)throw new IllegalStateException("No camera stream map");
            Size[] sizes=map.getOutputSizes(ImageFormat.JPEG);
            Size best=null;
            for(Size s:sizes){if(Math.max(s.getWidth(),s.getHeight())>2048)continue;if(best==null||(long)s.getWidth()*s.getHeight()>(long)best.getWidth()*best.getHeight())best=s;}
            if(best==null)throw new IllegalStateException("No bounded JPEG size");
            Integer sensor=ch.get(CameraCharacteristics.SENSOR_ORIENTATION);
            int display=rotation==Surface.ROTATION_90?90:rotation==Surface.ROTATION_180?180:rotation==Surface.ROTATION_270?270:0;
            final int jpegOrientation=((sensor==null?0:sensor)+(front?display:-display)+360)%360;
            reader=ImageReader.newInstance(best.getWidth(),best.getHeight(),ImageFormat.JPEG,2);
            reader.setOnImageAvailableListener(r->{
                if(g!=generation)return;
                Bitmap b=null;
                try(Image im=r.acquireLatestImage()){
                    if(im==null)return;
                    ByteBuffer buf=im.getPlanes()[0].getBuffer();byte[] bytes=new byte[buf.remaining()];buf.get(bytes);
                    android.media.ExifInterface exif=new android.media.ExifInterface(new java.io.ByteArrayInputStream(bytes));
                    int o=exif.getAttributeInt(android.media.ExifInterface.TAG_ORIENTATION,1);
                    b=BitmapFactory.decodeByteArray(bytes,0,bytes.length);
                    if(b==null)throw new IllegalStateException("JPEG decode failed");
                    Matrix m=new Matrix();
                    if(o==2)m.setScale(-1,1);
                    else if(o==3)m.setRotate(180);
                    else if(o==4)m.setScale(1,-1);
                    else if(o==5){m.setRotate(90);m.postScale(-1,1);}
                    else if(o==6)m.setRotate(90);
                    else if(o==7){m.setRotate(-90);m.postScale(-1,1);}
                    else if(o==8)m.setRotate(-90);
                    if(!m.isIdentity()){Bitmap x=Bitmap.createBitmap(b,0,0,b.getWidth(),b.getHeight(),m,true);if(x!=b){b.recycle();b=x;}}
                }catch(Exception e){if(b!=null)b.recycle();fail(g,"Camera image failed: "+e.getMessage());return;}
                success(g,b);
            },handler);
            manager.openCamera(id,new CameraDevice.StateCallback(){
                public void onOpened(CameraDevice d){
                    if(g!=generation){d.close();return;}
                    camera=d;
                    try{
                        d.createCaptureSession(Collections.singletonList(reader.getSurface()),new CameraCaptureSession.StateCallback(){
                            public void onConfigured(CameraCaptureSession s){
                                if(g!=generation){s.close();return;}
                                session=s;
                                try{
                                    CaptureRequest.Builder b=d.createCaptureRequest(CameraDevice.TEMPLATE_STILL_CAPTURE);
                                    b.addTarget(reader.getSurface());b.set(CaptureRequest.CONTROL_MODE,CameraMetadata.CONTROL_MODE_AUTO);
                                    b.set(CaptureRequest.JPEG_ORIENTATION,jpegOrientation);
                                    s.capture(b.build(),new CameraCaptureSession.CaptureCallback(){
                                        public void onCaptureFailed(CameraCaptureSession se,CaptureRequest req,CaptureFailure f){fail(g,"Capture failed: "+f.getReason());}
                                    },handler);
                                }catch(Exception e){fail(g,"Capture failed: "+e.getMessage());}
                            }
                            public void onConfigureFailed(CameraCaptureSession s){s.close();fail(g,"Camera configuration failed");}
                        },handler);
                    }catch(Exception e){fail(g,"Camera session failed: "+e.getMessage());}
                }
                public void onDisconnected(CameraDevice d){d.close();fail(g,"Camera disconnected");}
                public void onError(CameraDevice d,int error){d.close();fail(g,"Camera error "+error);}
            },handler);
            handler.postDelayed(()->fail(g,"Camera capture timed out"),12000);
        }catch(Exception e){fail(g,"Camera unavailable: "+e.getMessage());}
    }
}
