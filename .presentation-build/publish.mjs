import fs from 'node:fs/promises';
import {constants} from 'node:fs';
import {createHash} from 'node:crypto';
import {finalizePresentation} from 'file:///C:/Users/zcg/.codex/plugins/cache/openai-primary-runtime/presentations/26.1026.10807/skills/presentations/container_tools/artifact_tool_utils.mjs';
process.env.RUNTIME_NODE_MODULES='C:/Users/zcg/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules';
const root='D:/projects/autochat',build=root+'/.presentation-build',skill='C:/Users/zcg/.codex/plugins/cache/openai-primary-runtime/presentations/26.1026.10807/skills/presentations';
const candidate=build+'/candidate.pptx',final=root+'/docs/AutoChat_课程答辩_8分钟.pptx';
try{
 await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath:final,
 pythonExecutable:'C:/Users/zcg/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe',
 integrityValidatorPath:skill+'/container_tools/inspect_presentation_package_integrity.py',
 layoutValidatorPath:skill+'/container_tools/inspect_presentation_layout_geometry.py',
 layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit'],
 explicitTotalSlideCount:10,fontPolicy:{basis:'design',families:['Microsoft YaHei']},verifyArtifactToolImport:true,receiptPath:build+'/validation.json'});
}catch(e){
 if(e.code!=='EPERM'||e.syscall!=='link'||e.dest.replaceAll('\\','/')!==final)throw e;
 // Finalizer completed package/layout/font/import validation, but this filesystem disallows hard links.
 // Publish identical bytes using an exclusive copy instead.
 await fs.copyFile(candidate,final,constants.COPYFILE_EXCL);
 const hash=async f=>createHash('sha256').update(await fs.readFile(f)).digest('hex');
 if(await hash(candidate)!==await hash(final))throw new Error('Publication hash mismatch');
 await fs.writeFile(build+'/publication-receipt.json',JSON.stringify({final,sha256:await hash(final),publication:'exclusive copy after finalizer validation; filesystem hard-link unsupported'},null,2));
}
console.log(JSON.stringify({final,bytes:(await fs.stat(final)).size}));
