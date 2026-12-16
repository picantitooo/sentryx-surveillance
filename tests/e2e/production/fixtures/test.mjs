import { test as base, expect } from '@playwright/test';
import { Panel } from '../pages/panel.mjs';
export const test=base.extend({
 panel: async({page,context},use,info)=>{
 // Fail closed for application writes; Clerk authentication is separate.
 await context.route('https://www.sentrixsurveillance.tech/api/**',route=>{
 const method=route.request().method();
 return ['GET','HEAD','OPTIONS'].includes(method)?route.continue():route.abort('blockedbyclient');
 });
 const profile=page.waitForResponse(r=>new URL(r.url()).pathname==='/api/auth/me' && r.ok(),{timeout:20000});
 const panel=new Panel(page);
 await panel.open();
 expect((await (await profile).json()).role).toBe(info.project.metadata.role);
 await use(panel);
 }
});
export {expect};
