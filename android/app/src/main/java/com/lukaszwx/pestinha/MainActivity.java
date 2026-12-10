package com.lukaszwx.pestinha;

import android.app.Activity;
import android.os.Bundle;
import android.graphics.Color;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.content.Intent;
import android.net.Uri;
import android.view.WindowInsets;
import android.widget.FrameLayout;
import androidx.webkit.WebViewAssetLoader;
import androidx.webkit.ServiceWorkerControllerCompat;
import androidx.webkit.ServiceWorkerClientCompat;
import androidx.webkit.WebViewFeature;

public final class MainActivity extends Activity {
 private WebView web;
 @Override public void onCreate(Bundle state) {
  super.onCreate(state);
  getWindow().setStatusBarColor(Color.rgb(17,10,27));
  getWindow().setNavigationBarColor(Color.rgb(17,10,27));
  FrameLayout frame=new FrameLayout(this);
  frame.setBackgroundColor(Color.rgb(17,10,27));
  web=new WebView(this);
  frame.addView(web,new FrameLayout.LayoutParams(-1,-1));
  frame.setOnApplyWindowInsetsListener((v,insets)->{
   if(android.os.Build.VERSION.SDK_INT>=30){
    android.graphics.Insets bars=insets.getInsets(WindowInsets.Type.systemBars());
    v.setPadding(bars.left,bars.top,bars.right,bars.bottom);
   }
   return insets;
  });
  setContentView(frame);
  WebViewAssetLoader loader=new WebViewAssetLoader.Builder().addPathHandler("/",new WebViewAssetLoader.AssetsPathHandler(this)).build();
  if(WebViewFeature.isFeatureSupported(WebViewFeature.SERVICE_WORKER_BASIC_USAGE)){
   ServiceWorkerControllerCompat.getInstance().setServiceWorkerClient(new ServiceWorkerClientCompat(){
    @Override public WebResourceResponse shouldInterceptRequest(WebResourceRequest r){return loader.shouldInterceptRequest(r.getUrl());}
   });
  }
  web.getSettings().setJavaScriptEnabled(true);
  web.getSettings().setDomStorageEnabled(true);
  web.getSettings().setAllowFileAccess(false);
  web.getSettings().setAllowContentAccess(false);
  web.setBackgroundColor(Color.rgb(17,10,27));
  web.setWebViewClient(new WebViewClient(){
   @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r){return loader.shouldInterceptRequest(r.getUrl());}
   @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){
    Uri u=r.getUrl();
    if("appassets.androidplatform.net".equals(u.getHost()))return false;
    if(r.isForMainFrame()&&"https".equals(u.getScheme())){try{startActivity(new Intent(Intent.ACTION_VIEW,u));}catch(Exception ignored){}}
    return true;
   }
  });
  web.loadUrl("https://appassets.androidplatform.net/index.html");
 }
 @Override protected void onPause(){if(web!=null){web.evaluateJavascript("if(window.pestinhaAtivo)window.pestinhaAtivo(false)",null);web.onPause();}super.onPause();}
 @Override protected void onResume(){super.onResume();if(web!=null){web.onResume();web.evaluateJavascript("if(window.pestinhaAtivo)window.pestinhaAtivo(true)",null);}}
 @Override protected void onDestroy(){if(web!=null){web.destroy();web=null;}super.onDestroy();}
}
