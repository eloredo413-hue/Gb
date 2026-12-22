package games.stardrifter;

import android.app.Activity;
import android.content.ContentValues;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.provider.MediaStore;
import android.util.Base64;
import android.view.Display;
import android.view.View;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.ValueCallback;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.util.HashMap;
import java.util.Map;

/** Shows the game, which is packed inside the app, full screen in the phone's own web engine. Nothing is loaded from the network. */
public class MainActivity extends Activity {
    private static final String HOST = "stardrifter.game", HOME = "https://" + HOST + "/index.html";
    private WebView web;

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        WindowManager.LayoutParams p = getWindow().getAttributes();
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        if (Build.VERSION.SDK_INT >= 28) p.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;   // draw beside the camera too
        Display d = getWindowManager().getDefaultDisplay();          // the fastest refresh the screen has at its present size
        Display.Mode best = d.getMode();
        for (Display.Mode m : d.getSupportedModes()) if (m.getPhysicalWidth() == best.getPhysicalWidth() && m.getPhysicalHeight() == best.getPhysicalHeight() && m.getRefreshRate() > best.getRefreshRate()) best = m;
        p.preferredDisplayModeId = best.getModeId();
        getWindow().setAttributes(p);

        web = new WebView(this);
        web.setBackgroundColor(0xff070a1c);
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        web.setVerticalScrollBarEnabled(false);
        web.setHorizontalScrollBarEnabled(false);
        web.setHapticFeedbackEnabled(false);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setTextZoom(100);
        s.setCacheMode(WebSettings.LOAD_NO_CACHE);
        web.addJavascriptInterface(new Bridge(), "AndroidApp");
        web.setWebViewClient(new Files());
        setContentView(web);
        immersive();
        web.loadUrl(HOME);
    }

    /** Answers every request of the page from the files in the app. */
    private class Files extends WebViewClient {
        @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
            Uri u = r.getUrl();
            if (!"https".equals(u.getScheme()) && !"http".equals(u.getScheme())) return null;       // blob: and data: stay inside the page
            Map<String, String> h = new HashMap<>();
            h.put("Cache-Control", "no-store");
            String path = u.getPath() == null ? "" : u.getPath().substring(1);
            if (HOST.equals(u.getHost())) try {
                InputStream in = getAssets().open("site/" + path, android.content.res.AssetManager.ACCESS_STREAMING);
                String type = type(path);
                return new WebResourceResponse(type, type.startsWith("text/") || type.endsWith("json") ? "utf-8" : null, 200, "OK", h, in);
            } catch (IOException e) { /* no such file */ }
            return new WebResourceResponse("text/plain", "utf-8", 404, "Not found", h, new ByteArrayInputStream(new byte[0]));
        }
        @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) { recreate(); return true; }   // out of memory: start again from the save
        @Override @SuppressWarnings("deprecation") public boolean shouldOverrideUrlLoading(WebView v, String url) { return !url.startsWith("https://" + HOST + "/"); }
    }
    private static String type(String p) {
        String[][] t = { { ".html", "text/html" }, { ".js", "text/javascript" }, { ".css", "text/css" }, { ".wasm", "application/wasm" }, { ".json", "application/json" }, { ".jpg", "image/jpeg" }, { ".png", "image/png" }, { ".webp", "image/webp" }, { ".mp3", "audio/mpeg" }, { ".woff2", "font/woff2" } };
        for (String[] e : t) if (p.endsWith(e[0])) return e[1];
        return "text/plain";
    }

    /** What the page may ask of the app: keep a picture from photo mode. */
    private class Bridge {
        @JavascriptInterface public boolean savePhoto(String base64) {
            if (Build.VERSION.SDK_INT < 29 && checkSelfPermission(android.Manifest.permission.WRITE_EXTERNAL_STORAGE) != PackageManager.PERMISSION_GRANTED) {
                requestPermissions(new String[] { android.Manifest.permission.WRITE_EXTERNAL_STORAGE }, 1);
                return false;
            }
            try {
                byte[] b = Base64.decode(base64, Base64.DEFAULT);
                ContentValues v = new ContentValues();
                v.put("_display_name", "stardrifter-" + System.currentTimeMillis() + ".jpg");
                v.put("mime_type", "image/jpeg");
                if (Build.VERSION.SDK_INT >= 29) v.put("relative_path", "Pictures/Stardrifter");
                Uri u = getContentResolver().insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, v);
                if (u == null) return false;
                OutputStream o = getContentResolver().openOutputStream(u);
                if (o == null) return false;
                try { o.write(b); } finally { o.close(); }
                return true;
            } catch (IOException | RuntimeException e) { return false; }
        }
    }

    @SuppressWarnings("deprecation") private void immersive() {
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
            | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
    }
    @Override public void onWindowFocusChanged(boolean focus) { super.onWindowFocusChanged(focus); if (focus) immersive(); }
    @Override protected void onPause() { web.onPause(); super.onPause(); }
    @Override protected void onResume() { super.onResume(); web.onResume(); immersive(); }
    @Override protected void onDestroy() { web.destroy(); super.onDestroy(); }
    @Override @SuppressWarnings("deprecation") public void onBackPressed() {      // back opens or closes the menu; on the title it leaves
        web.evaluateJavascript("!!(window.appBack && window.appBack())", new ValueCallback<String>() {
            @Override public void onReceiveValue(String v) { if (!"true".equals(v)) finish(); }
        });
    }
}
