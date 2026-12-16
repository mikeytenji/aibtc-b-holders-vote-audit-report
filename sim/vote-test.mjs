import { initSimnet } from "@stacks/clarinet-sdk";
import { Cl } from "@stacks/transactions";
const simnet = await initSimnet("./Clarinet.toml");
const deployer = simnet.getAccounts().get("deployer");
const TERMS = "YES sends to DESTINATION, the B community multisig: the sBTC the white hats recovered from b-faktory-pool (6,927,171 sats), minus 304,000 sats spent buying back B, minus 884,673 sats for the 2,291.9 STX of white-hat gas (386 sats per STX, Kraken 2026-12-16), so 5,738,498 sats, plus the 286,066,651 B bought back with those 304,000 sats.";
const top1 = "SMAQBT70FCQQQZ56DJW0YKDY5SXPSN1KD8DJ8WPP";
const top2 = "SPWK34YZPVW724K9C8NRZA6VT4YDA2PB5SSD1VYF";
function vote(who, yes, terms=TERMS){
  const r = simnet.callPublicFn("b-blocks-vote","vote",[Cl.bool(yes),Cl.stringAscii(terms)],who);
  console.log(who.slice(0,10), yes?"YES":"NO", Cl.prettyPrint(r.result));
}
function result(){ console.log(Cl.prettyPrint(simnet.callReadOnlyFn("b-blocks-vote","get-result",[],deployer).result)); }
vote(top1,true); vote(top1,true); vote(top2,false,"wrong terms"); vote(top2,false); vote(deployer,true);
result();
simnet.mineEmptyBurnBlocks(1008);
result();
vote("SP4BFY10R39WQKAB3HT2VADFEAR2JQN6VF7FHZ6B",true);
