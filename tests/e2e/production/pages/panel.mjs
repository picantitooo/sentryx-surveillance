import { expect } from '@playwright/test';
export class Panel {
 constructor(page){this.page=page;this.nav=page.getByRole('navigation',{name:'Navegación principal'});}
 async open(){await this.page.goto('/');await expect(this.nav).toBeVisible();}
 async menu(name){await this.nav.getByRole('button',{name,exact:true}).click();}
 async response(path,action){
 const pending=this.page.waitForResponse(r=>new URL(r.url()).pathname===path && r.request().method()==='GET',{timeout:20000});
 await action(); const r=await pending; expect(r.ok(),`${path}: HTTP ${r.status()}`).toBeTruthy(); return r;
 }
 async table(selector,cell,expected,empty){
 const table=this.page.locator(selector);
 await expect.poll(async()=>{
 const snapshot=await table.evaluate((t,c)=>({empty:t.querySelector('.table-empty')?.textContent?.trim(),values:[...t.querySelectorAll(c)].map(e=>e.textContent.trim())}),cell);
 if(snapshot.empty) return snapshot.empty.includes(empty);
 return snapshot.values.length>0 && snapshot.values.every(v=>v.toLocaleLowerCase()===expected.toLocaleLowerCase());
 },{timeout:20000}).toBe(true);
 }
}
