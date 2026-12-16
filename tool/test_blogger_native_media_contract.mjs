import { readFileSync, existsSync } from "node:fs";
import { resolve, join } from "node:path";
import { execFileSync } from "node:child_process";

const base=process.env.TESTAGRAM_SIX_ROOT||"/tmp/testagram-six";
const contract=JSON.parse(readFileSync("integration-contract.json","utf8"));
const expected={
 main:"Trendyzima/blogger-and-GitHub-",
 flutter:"Trendyzima/testagram-flutter-client-",
 api:"Trendyzima/testagram-api",
 actionsRank:"Trendyzima/actions-rank",
 federation:"Trendyzima/federation",
 cdn:"Trendyzima/cdn-"
};
const fail=[];
const check=(v,m)=>{if(!v)fail.push(m)};
const read=(key,path)=>readFileSync(resolve(base,key,path),"utf8");
const has=(s,v)=>s.includes(v);
const names=contract.approved_repositories||[];
check(names.length===6&&[...names].sort().join(",")===Object.values(expected).sort().join(","),"approved_repositories must be exactly the six owner-approved repos");
check(contract.contract_version>=86,"contract_version must be at least 86");
check(contract.media_storage_authority?.canonical_binary_host==="Blogger","Blogger must be the canonical binary host");
check(contract.media_storage_authority?.worker_proxy_bytes===false&&contract.media_storage_authority?.cdn_runtime===false,"Worker byte proxy and CDN runtime must remain disabled");
check((contract.dual_provider_video_policy?.providers||[]).join(",")==="blogger","native video provider set must be Blogger-only");
check((contract.dual_provider_video_policy?.youtube_upload||"").includes("Disabled"),"Testagram-authored YouTube upload must remain disabled");
for(const [key,repo] of Object.entries(expected)){
 const pin=contract.repository_pins?.[repo];
 if(!pin||!/^[0-9a-f]{40}$/.test(pin))fail.push("missing production pin for "+repo);
 if(key!=="actionsRank"){
  const dir=resolve(base,key);
  if(!existsSync(dir))fail.push("missing checkout for "+key);
  else{
   const actual=execFileSync("git",["-C",dir,"rev-parse","HEAD"],{encoding:"utf8"}).trim();
   const selected=process.env.TESTAGRAM_PIN_MODE==="candidate"?(contract.candidate_pins||{})[repo]:pin;
   if(selected&&actual!==selected)fail.push(key+" checkout SHA does not match selected immutable pin");
  }
 }
}

const mainDoc=read("main","docs/SIX_REPOSITORY_INTEGRATION.md");
const worker=read("main","worker/index.ts");
const classifier=read("main","worker/video-classification.ts");
const web=read("main","src/main.tsx");
const webFeed=read("main","src/blogger.ts");
check(has(mainDoc,"sole Testagram product runtime")&&has(mainDoc,"Blogger is the canonical binary host")&&has(mainDoc,"D1 stores metadata only"),"Main must own runtime and Blogger media lifecycle");
const feedStart=worker.indexOf('if(p==="/api/public/videos"&&r.method==="GET"){');
const feedEnd=worker.indexOf('if(p==="/api/public/blogger-video"',feedStart);
const nativeFeed=worker.slice(feedStart,feedEnd);
check(feedStart>=0&&feedEnd>feedStart,"Main Blogger video feed and resolver routes must exist");
check(has(nativeFeed,"blogger_public_posts")&&!has(nativeFeed,"youtube_public_videos")&&!has(nativeFeed,"'youtube' AS provider"),"native public video feed must be Blogger-only");
check(has(worker,'p==="/api/youtube/uploads"')&&has(worker,"supported:false},410"),"YouTube upload endpoints must be retired with HTTP 410");
check(has(classifier,"video.g?token=")&&has(classifier,"blogger.googleusercontent.com")&&!has(classifier,"youtube.com"),"canonical video classification must accept Blogger only");
check(has(webFeed,'post.provider==="blogger"&&isBloggerHostedVideoUrl(post.video)'),"web Reels must filter to verified Blogger playback URLs");
check(has(web,"BloggerMediaPicker")&&!has(web,"YouTubeVideoUploader")&&!has(web,"compose-youtube-secondary"),"web composer must have one Blogger publishing path");

const flutterDoc=read("flutter","docs/SIX_REPOSITORY_INTEGRATION.md");
const shell=read("flutter","lib/app/main_shell.dart");
const player=read("flutter","lib/features/video/blogger_video_feed_screen.dart");
check(has(flutterDoc,"only the Cloudflare Worker"),"Flutter must consume only Main's Cloudflare Worker");
check(has(shell,"BloggerVideoFeedScreen")&&!has(shell,"video_feed_screen.dart"),"Flutter navigation must use the unified Blogger video feed");
check(has(player,"video_player")&&has(player,"WebViewWidget")&&has(player,"rangeVerified"),"Flutter must implement ExoPlayer and range-verified direct media");
check(has(player,"blogger.com/video.g")&&has(player,"youtube.com"),"Flutter must preserve Blogger token players and block YouTube hosts");

const apiDoc=read("api","docs/SIX_REPOSITORY_INTEGRATION.md");
const openapi=read("api","contracts/openapi/main-worker-media-v1.yaml");
check(has(apiDoc,"Blogger")&&has(apiDoc,"control plane"),"API repo must remain contract control plane");
check(has(openapi,"/api/public/videos:")&&has(openapi,"/api/public/blogger-video:")&&has(openapi,"/api/media/upload-session:"),"Main Worker media OpenAPI routes must exist");
for(const name of ["blogger-media-asset-v1.schema.json","blogger-media-upload-session-v1.schema.json","blogger-media-upload-status-v1.schema.json","blogger-video-playback-v1.schema.json"]){
 const path=resolve(base,"api","contracts","schemas",name);
 try{JSON.parse(readFileSync(path,"utf8"));}catch{fail.push("invalid/missing API schema "+name);}
}
const playback=JSON.parse(readFileSync(resolve(base,"api","contracts","schemas","blogger-video-playback-v1.schema.json"),"utf8"));
check(playback.required.includes("rangeVerified")&&playback.properties.playerMode.enum.includes("native")&&playback.properties.playerMode.enum.includes("blogger_native"),"API playback schema must separate direct and tokenized Blogger playback");

const federationDoc=read("federation","docs/SIX_REPOSITORY_INTEGRATION.md");
const federationContract=read("federation","INTEGRATION_CONTRACT.md");
check(has(federationDoc,"never fetches, copies, transforms")&&has(federationContract,"Blogger"),"Federation must export public references only");
const cdnDoc=read("cdn","docs/SIX_REPOSITORY_INTEGRATION.md");
const cdnReadme=read("cdn","README.md");
check(has(cdnDoc,"compatibility tooling only")&&has(cdnReadme,"not a deployed Testagram media service"),"CDN must remain compatibility-only");

if(fail.length){for(const m of fail)console.error("FAIL:",m);process.exitCode=1;}
else console.log("PASS: six-repository Blogger-native media contract and immutable source pins");
