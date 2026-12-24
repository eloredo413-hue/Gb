package shaggy.cat;
import android.app.Activity;
import android.content.Context;
import android.content.res.AssetManager;
import android.media.AudioFormat;
import android.media.AudioManager;
import android.media.AudioTrack;
import android.os.Build;
import android.os.Bundle;
import android.os.Vibrator;
import android.view.*;
/** The frame round the game: gives it a surface to draw on, fingers, keys and sticks, and carries its sound to the speaker. The game itself is written in C. */
public class Game extends Activity implements SurfaceHolder.Callback {
    static { System.loadLibrary("game"); }
    native void create(AssetManager a, String dir); native void surface(Surface s, int w, int h); native void state(int running); native void touch(int kind, int id, float x, float y); native void key(int bits, int down); native void axis(float x, float y, float cx, float cy); native void inset(float l, float r); native void mix(short[] a); native void debug(int n);
    private SurfaceView v; private volatile Thread snd; private boolean running, focus, has;
    @Override public void onCreate(Bundle b) {
        super.onCreate(b); requestWindowFeature(Window.FEATURE_NO_TITLE); getWindow().addFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN | WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); setVolumeControlStream(AudioManager.STREAM_MUSIC);
        if (Build.VERSION.SDK_INT >= 28) try { WindowManager.LayoutParams p = getWindow().getAttributes(); p.getClass().getField("layoutInDisplayCutoutMode").setInt(p, 1); getWindow().setAttributes(p); } catch (Throwable e) { }
        create(getAssets(), getFilesDir().getAbsolutePath()); v = new SurfaceView(this); v.getHolder().addCallback(this); v.setFocusable(true); v.setFocusableInTouchMode(true); setContentView(v); v.requestFocus(); hide();
        int n = getIntent() == null ? 0 : getIntent().getIntExtra("n", 0); if (n != 0) debug(n);
    }
    @Override protected void onNewIntent(android.content.Intent i) { int n = i == null ? 0 : i.getIntExtra("n", 0); if (n != 0) debug(n); }
    private void hide() { if (Build.VERSION.SDK_INT >= 19) getWindow().getDecorView().setSystemUiVisibility(0x1706); else getWindow().getDecorView().setSystemUiVisibility(1); }
    @Override public void onWindowFocusChanged(boolean f) { super.onWindowFocusChanged(f); focus = f; if (f) { hide(); insets(); } go(); }
    private void insets() { if (Build.VERSION.SDK_INT >= 28) try { Object w = View.class.getMethod("getRootWindowInsets").invoke(v), c = w == null ? null : w.getClass().getMethod("getDisplayCutout").invoke(w); int l = 0, r = 0; if (c != null) { l = (Integer) c.getClass().getMethod("getSafeInsetLeft").invoke(c); r = (Integer) c.getClass().getMethod("getSafeInsetRight").invoke(c); } float n = Math.max(1, v.getWidth()); inset(l / n, r / n); } catch (Throwable e) { } }
    private void go() { boolean r = running && focus; if (r == has) return; has = r; state(r ? 1 : 0); if (r) { final Thread t = new Thread("sound") { @Override public void run() { play(this); } }; snd = t; t.start(); } else { Thread t = snd; snd = null; if (t != null) try { t.join(700); } catch (InterruptedException e) { } } }
    private void play(Thread me) {
        android.os.Process.setThreadPriority(android.os.Process.THREAD_PRIORITY_URGENT_AUDIO); int m = AudioTrack.getMinBufferSize(44100, AudioFormat.CHANNEL_OUT_STEREO, AudioFormat.ENCODING_PCM_16BIT); if (m <= 0) m = 16384;
        AudioTrack a = null; try { a = new AudioTrack(AudioManager.STREAM_MUSIC, 44100, AudioFormat.CHANNEL_OUT_STEREO, AudioFormat.ENCODING_PCM_16BIT, Math.max(m, 8192), AudioTrack.MODE_STREAM); a.play(); short[] b = new short[1024]; while (snd == me) { mix(b); if (a.write(b, 0, b.length) < 0) Thread.sleep(20); } a.pause(); a.flush(); } catch (Throwable e) { } finally { if (a != null) a.release(); }
    }
    @Override protected void onResume() { super.onResume(); running = true; go(); }
    @Override protected void onPause() { running = false; go(); super.onPause(); }
    @Override public void surfaceCreated(SurfaceHolder h) { }
    private int sw, sh, want;      // how many lines the picture has at most, times 1000, and how many hundredths of the screen's it takes
    public void size(final int n) { runOnUiThread(new Runnable() { @Override public void run() { want = n; fit(); } }); }
    private boolean fit() {      // true: the surface has the size it should have. Otherwise it is asked for, and surfaceChanged comes once more
        int vw = v.getWidth(), vh = v.getHeight(); if (want == 0 || vw < 2 || vh < 2) return true; int h = Math.min(vh, want / 1000) * (want % 1000) / 100 & ~1, w = (int) ((long) vw * h / vh) & ~1; if (h >= vh - 1) { h = vh; w = vw; } if (sw == w && sh == h) return true; v.getHolder().setFixedSize(w, h); return false;
    }
    @Override public void surfaceChanged(SurfaceHolder h, int f, int w, int hh) { insets(); sw = w; sh = hh; if (fit()) surface(h.getSurface(), w, hh); }
    @Override public void surfaceDestroyed(SurfaceHolder h) { surface(null, 0, 0); }
    @Override public boolean dispatchTouchEvent(MotionEvent e) {
        float w = Math.max(1, v.getWidth()), h = Math.max(1, v.getHeight()); int a = e.getActionMasked(), i = e.getActionIndex();
        if (a == MotionEvent.ACTION_DOWN || a == MotionEvent.ACTION_POINTER_DOWN) touch(1, e.getPointerId(i), e.getX(i) / w, e.getY(i) / h); else if (a == MotionEvent.ACTION_UP || a == MotionEvent.ACTION_POINTER_UP) touch(0, e.getPointerId(i), e.getX(i) / w, e.getY(i) / h); else if (a == MotionEvent.ACTION_MOVE) for (int k = 0; k < e.getPointerCount(); k++) touch(2, e.getPointerId(k), e.getX(k) / w, e.getY(k) / h); else if (a == MotionEvent.ACTION_CANCEL) touch(-1, 0, 0, 0);
        return true;
    }
    private static int bit(int k) {      // as the DS numbers its keys: A 1, B 2, SELECT 4, START 8, right 16, left 32, up 64, down 128, R 256, L 512, X 1024, Y 2048, back 4096
        switch (k) { case 96: case 54: case 62: return 1; case 97: case 52: return 2; case 109: case 59: return 4; case 108: case 66: case 82: return 8; case 22: return 16; case 21: return 32; case 19: return 64; case 20: return 128; case 103: case 105: case 33: return 256; case 102: case 104: case 45: return 512; case 99: case 47: return 1024; case 100: case 29: return 2048; case 4: case 111: return 4096; } return 0;
    }
    @Override public boolean dispatchKeyEvent(KeyEvent e) { int b = bit(e.getKeyCode()); if (e.getKeyCode() == 4 && (e.getSource() & 0x401) == 0x401) b = 2; if (b == 0) return super.dispatchKeyEvent(e); if (e.getAction() == KeyEvent.ACTION_DOWN && e.getRepeatCount() == 0) key(b, 1); else if (e.getAction() == KeyEvent.ACTION_UP) key(b, 0); return true; }
    private int hat;
    @Override public boolean dispatchGenericMotionEvent(MotionEvent e) {
        if ((e.getSource() & 0x01000010) != 0x01000010) return super.dispatchGenericMotionEvent(e); axis(e.getAxisValue(0), e.getAxisValue(1), e.getAxisValue(11), e.getAxisValue(14)); float x = e.getAxisValue(15), y = e.getAxisValue(16); int h = (x > .5f ? 16 : 0) | (x < -.5f ? 32 : 0) | (y < -.5f ? 64 : 0) | (y > .5f ? 128 : 0); if ((hat & ~h) != 0) key(hat & ~h, 0); if ((h & ~hat) != 0) key(h & ~hat, 1); hat = h; return true;
    }
    public void buzz(final int ms) { try { Vibrator b = (Vibrator) getSystemService(Context.VIBRATOR_SERVICE); if (b != null) b.vibrate(ms); } catch (Throwable e) { } }
    public void leave(int n) { runOnUiThread(new Runnable() { @Override public void run() { moveTaskToBack(true); } }); }
}
