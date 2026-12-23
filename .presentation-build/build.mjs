import fs from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { Presentation, PresentationFile } from 'file:///C:/Users/zcg/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';

const ROOT='D:/projects/autochat';
const BUILD=ROOT+'/.presentation-build';
const OUT=ROOT+'/docs/AutoChat_课程答辩_8分钟.pptx';
const SKILL='C:/Users/zcg/.codex/plugins/cache/openai-primary-runtime/presentations/26.1026.10807/skills/presentations';
const PY='C:/Users/zcg/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe';
process.env.RUNTIME_NODE_MODULES='C:/Users/zcg/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules';
await fs.mkdir(BUILD+'/renders',{recursive:true});
await fs.mkdir(ROOT+'/docs',{recursive:true});
const md=await fs.readFile(ROOT+'/docs/AutoChat_8分钟答辩演讲稿与PPT分镜.md','utf8');
const speeches=md.split('## 二、逐页演讲稿')[1].split('## 三、排练和制作说明')[0].split(/### 第 \d+ 页/).slice(1).map(x=>x.trim());
const p=Presentation.create({slideSize:{width:1280,height:720}});
const C={green:'#17654D',dark:'#102E27',ink:'#17352D',muted:'#5B6D65',light:'#EDF4F0',white:'#FFFFFF',amber:'#946120',pale:'#F6F8F7',gray:'#C7D5CE'};
const FONT='Microsoft YaHei';
function text(s,str,x,y,w,h,size=26,color=C.ink,bold=false,align='left'){
 const sh=s.shapes.add({geometry:'textbox',name:str.slice(0,36),position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
 sh.text=str; sh.text.style={typeface:FONT,fontSize:size,color,bold,alignment:align}; sh.text.insets=0; return sh;
}
function rect(s,x,y,w,h,fill,line='none'){
 return s.shapes.add({geometry:'rect',position:{left:x,top:y,width:w,height:h},fill,line:{fill:line,width:line==='none'?0:1}});
}
function arrow(s,x,y,w=42,color=C.gray){return s.shapes.add({geometry:'rightArrow',position:{left:x,top:y,width:w,height:20},fill:color,line:{fill:'none',width:0}});}
function slide(n,title,{dark=false,sub='',source='README.md'}={}){
 const s=p.slides.add();s.background.fill=dark?C.dark:C.white;
 text(s,String(n).padStart(2,'0'),1178,653,48,28,18,dark?'#B8D3C7':C.muted);
 if(title)text(s,title,64,55,1150,66,40,dark?C.white:C.ink,true);
 if(sub)text(s,sub,66,134,1140,44,22,dark?'#B8D3C7':C.muted);
 s.speakerNotes.text=speeches[n-1]+'\n\n资料依据：'+source+'。';
 return s;
}
async function image(s,file,x,y,w,h){
 const b=await fs.readFile(ROOT+'/'+file);
 s.images.add({blob:b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),contentType:'image/png',alt:'AutoChat 合成演示界面',fit:'contain',position:{left:x,top:y,width:w,height:h}});
}
function node(s,label,detail,x,y,w=235,h=180,fill=C.light){
 rect(s,x,y,w,h,fill);text(s,label,x+20,y+24,w-40,44,27,C.green,true);text(s,detail,x+20,y+82,w-40,h-90,23,C.ink);
}

// 1. Cover, product evidence is an existing screenshot.
{
 const s=slide(1,'',{dark:true});
 text(s,'AutoChat',66,139,675,110,88,C.white,true);
 text(s,'让回应更有分寸',70,264,650,80,48,C.white,true);
 text(s,'基于对话分析与候选生成的\n桌面聊天助手',72,385,570,94,28,'#C2DACE');
 text(s,'课程展示 / 项目答辩',72,613,550,35,21,'#AACDBD');
 await image(s,'design/panel-reply-demo.png',791,70,365,550);
 text(s,'合成示例',820,627,300,28,17,'#AACDBD');
}
// 2. Recreated editable conversation diagram.
{
 const s=slide(2,'同一句话，可能有不同理解',{sub:'聊天中的难点，往往藏在没有明说的部分',source:'frontend/src/fixtures/demo.ts'});
 text(s,'对方',72,220,70,30,19,C.muted);text(s,'最近真的有点累。',165,211,590,54,34);
 text(s,'我',72,305,70,30,19,C.muted);text(s,'工作上的事吗？',165,297,590,54,34);
 text(s,'对方',72,405,70,30,19,C.muted);text(s,'嗯，先不聊工作了。',165,387,1000,74,46,C.green,true);
 text(s,'明确表达',72,530,180,34,22,C.green,true);text(s,'暂停工作话题',72,574,460,50,30);
 text(s,'仍需确认',675,530,180,34,22,C.amber,true);text(s,'想换话题，还是想休息？',675,574,520,50,30);
}
// 3. One screenshot with a clear sequence outside it.
{
 const s=slide(3,'从录入消息，到修改并复制回复',{sub:'手动录入   /   主动分析   /   核对依据   /   修改并复制'});
 await image(s,'design/workbench-demo.png',190,187,900,440);
 text(s,'最终发送由用户完成',64,642,800,34,24,C.green,true);
}
// 4. Native editable pipeline.
{
 const s=slide(4,'动态模式的模型分工',{sub:'把可能解释、证据判断与表达措辞分开处理',source:'README.md；JEV_WORDING_INTEGRATION_REPORT.md'});
 const xs=[64,360,656,952],ww=[230,230,230,264];
 node(s,'DeepSeek','提出可能解释\n附上原文引用',xs[0],247,ww[0],198);
 node(s,'程序校验','核验引用来源\n过滤重复与无效项',xs[1],247,ww[1],198,C.pale);
 node(s,'Jev','判断支持度\n证据状态与方向',xs[2],247,ww[2],198);
 node(s,'DeepSeek','结合判断材料\n生成候选短句',xs[3],247,ww[3],198);
 [305,601,897].forEach(x=>arrow(s,x,334,42));
 text(s,'通常调用：DeepSeek 两次，Jev 一次',64,505,1150,45,28,C.green,true);
 text(s,'人格与语气样本只进入最后的措辞阶段',64,571,1150,40,25,C.muted);
 text(s,'引用真实存在，仍需核对它是否支持解释',64,626,1100,30,20,C.muted);
}
// 5. Evidence map, fully editable.
{
 const s=slide(5,'原文如何约束候选回复',{sub:'用同一段对话，区分直接依据与可能解释',source:'frontend/src/fixtures/demo.ts；JEV_WORDING_INTEGRATION_REPORT.md'});
 text(s,'原文',64,218,300,32,23,C.muted);
 text(s,'“先不聊工作了”',64,268,550,58,37,C.green,true);
 text(s,'“有点累”',64,391,550,58,37);
 text(s,'希望暂停工作话题',668,263,540,48,31,C.green,true);
 text(s,'有直接文字依据',668,315,540,35,22,C.muted);
 text(s,'希望被安慰',668,386,540,48,31,C.amber,true);
 text(s,'仍需更多上下文',668,438,540,35,22,C.muted);
 arrow(s,574,286,48);arrow(s,574,408,48);
 text(s,'候选回复',64,532,250,32,22,C.muted);
 text(s,'好，不聊工作了。想聊点什么？',64,578,1140,58,37,C.green,true);
 text(s,'合成示例，模型判断需人工核对',64,660,900,28,17,C.muted);
}
// 6. Voice comparison as typographic editorial composition.
{
 const s=slide(6,'同样的意思，不同的表达习惯',{source:'PERSONA_SKILLS.md；frontend/src/fixtures/demo.ts'});
 text(s,'自然短句',64,200,1080,35,24,C.green,true);
 text(s,'好，不聊工作了。想聊点什么？',64,253,1150,69,38);
 text(s,'温和关心',64,368,1080,35,24,C.green,true);
 text(s,'好，那先不聊工作。\n想聊点别的，还是安静待一会儿？',64,420,1150,119,37);
 text(s,'内置语气 / 本人表达样本 / 文件人格',64,597,1140,40,25,C.muted);
 text(s,'风格改变表达方式，事实仍需核对',64,654,1140,28,20,C.green);
}
// 7. Context-state lifecycle diagram.
{
 const s=slide(7,'上下文变化后，旧候选自动失效',{source:'README.md；SESSION_STORAGE.md；autochat/ui_service.py'});
 node(s,'原文变化','新增、撤回\n或恢复本地记录',64,218,245,175);
 node(s,'版本更新','旧分析与候选\n失效',438,218,290,175,C.pale);
 node(s,'重新分析','使用当前\n有效上下文',858,218,358,175);
 arrow(s,339,292,62);arrow(s,762,292,62);
 text(s,'复制草稿',64,471,450,52,32,C.green,true);text(s,'用户确认已发送',690,471,510,52,32,C.green,true);
 text(s,'只写入剪贴板',64,534,470,38,25);text(s,'才记录为本人消息',690,534,510,38,25);
 text(s,'会话原文可以恢复，重启后需重新分析',64,623,1100,40,24,C.muted);
}
// 8. Architecture is an editable diagram, panel screenshot is original.
{
 const s=slide(8,'桌面工作台的实现架构',{source:'FRONTEND_IMPLEMENTATION_REPORT.md；SESSION_STORAGE.md'});
 const layers=[['界面层','React + TypeScript'],['桌面层','PySide6 / QtWebEngine'],['服务层','Python UIService'],['能力层','模型编排、版本校验与会话存储']];
 layers.forEach(([a,b],i)=>{const y=196+i*90;rect(s,64,y,734,74,i===2?C.green:C.light);text(s,a,84,y+20,140,35,23,i===2?C.white:C.green,true);text(s,b,245,y+19,535,38,24,i===2?C.white:C.ink);});
 await image(s,'design/panel-demo.png',885,173,283,386);
 text(s,'工作台、轻面板与悬浮入口\n共享同一会话服务',878,585,334,67,22,C.muted);
 text(s,'密钥保存在 Windows 凭据管理器，网页侧只接收配置状态',64,617,756,60,21,C.muted);
}
// 9. Evidence and limits, no invented performance chart.
{
 const s=slide(9,'已有验证与当前边界',{source:'SESSION_STORAGE.md；DYNAMIC_SUBTEXT_REPORT.md；README.md'});
 text(s,'已有证据',64,195,520,42,30,C.green,true);text(s,'仍待验证',690,195,520,42,30,C.amber,true);
 text(s,'可操作的桌面原型\n模型接口与流程冒烟\n关键状态回归测试',64,265,525,180,29);
 text(s,'真实会话质量\n候选采纳与用户修改量\n长期使用体验',690,265,525,180,29);
 text(s,'74 项',64,471,300,80,62,C.green,true);text(s,'Python 回归通过\n会话存储实施记录，本次未重跑',337,479,858,75,23,C.muted);
 text(s,'当前通过手动录入与复制使用，自动读取和自动发送尚未稳定实现',64,587,1140,56,22,C.muted);
 text(s,'合成测试不能推断真实聊天准确率',64,653,1080,30,22,C.amber,true);
}
// 10. Evaluation roadmap and a quiet ending.
{
 const s=slide(10,'下一步：同输入下的对照评测',{dark:true,source:'README.md；scripts/compare_dynamic.py'});
 const cols=[64,477,890];
 ['仅 DeepSeek','固定 Jev + DeepSeek','动态模式'].forEach((t,i)=>text(s,t,cols[i],218,365,55,29,C.white,true));
 ['单模型基线','判断后生成','提出假设后判断与生成'].forEach((t,i)=>text(s,t,cols[i],283,365,58,23,'#AACDBD'));
 text(s,'观察什么',64,394,300,40,23,'#AACDBD');
 text(s,'候选采纳     用户修改量     事实错误\n端到端耗时     调用成本',64,449,1130,112,31,C.white);
 text(s,'让每一次回应，都有依据，也有人的判断',64,602,1150,58,34,C.white,true);
}

await fs.writeFile(BUILD+'/presentation.json',JSON.stringify(p.toProto()));
await (await PresentationFile.exportPptx(p)).save(BUILD+'/candidate.pptx');
for(let i=0;i<p.slides.items.length;i++){
 const png=await p.export({slide:p.slides.items[i],format:'png',scale:1});
 await fs.writeFile(BUILD+'/renders/slide-'+String(i+1).padStart(2,'0')+'.png',new Uint8Array(await png.arrayBuffer()));
 console.log('Rendered '+(i+1));
}
const {finalizePresentation}=await import(pathToFileURL(SKILL+'/container_tools/artifact_tool_utils.mjs').href);
const result=await finalizePresentation({workspaceDir:ROOT,candidatePath:BUILD+'/candidate.pptx',finalPath:OUT,pythonExecutable:PY,
 integrityValidatorPath:SKILL+'/container_tools/inspect_presentation_package_integrity.py',
 layoutValidatorPath:SKILL+'/container_tools/inspect_presentation_layout_geometry.py',
 layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit'],
 explicitTotalSlideCount:10,fontPolicy:{basis:'design',families:[FONT]},verifyArtifactToolImport:true,
 receiptPath:BUILD+'/validation.json'});
console.log(JSON.stringify(result));
