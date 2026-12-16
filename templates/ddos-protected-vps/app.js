"use strict";

const reviewDate = "2026-12-14";
const unknown = "Unknown (unverified)";
const plans = [
  {
    name: "Cloudzy", price: 2.48, currency: "USD", priceNote: "Advertised 50% promotion; regular $4.95/mo. Promotion duration and renewal price not stated; confirm at checkout.",
    mitigation: unknown, gbps: null, mode: "included", modeNote: "Volumetric mitigation on all VPS plans.",
    network: "US regions including Miami, Dallas and Los Angeles. Entry plan: 1 TB/mo. 40 Gbps advertised uplink.",
    transfer: 1, games: true, policy: "Minecraft, CS2 and Valheim are named. Game-specific port rules: not stated.",
    pricing: "https://cloudzy.com/usa-vps", details: "https://cloudzy.com/ddos-protected-vps/"
  },
  {
    name: "REGXA", price: 4.50, currency: "USD", priceNote: "Cloud VPS x1 listed monthly price.",
    mitigation: "17+ Tbps advertised. PPS: " + unknown + ".", gbps: 17000,
    mode: "included", modeNote: "Provider says public cloud plans include protection.",
    network: "US catalog. New York is advertised separately. US transfer is unmetered. 1 Gbps plan connection.",
    transfer: Infinity, games: true, policy: "Gaming VPS is advertised. Game-specific port rules: not stated.",
    pricing: "https://regxa.com/ddos-protected-vps", details: "https://regxa.com/gaming-vps"
  },
  {
    name: "OVHcloud US", price: 4.54, currency: "USD", priceNote: "VPS-1 advertised starting rate. Confirm term and location in configurator.",
    mitigation: unknown, gbps: null, mode: "included", modeNote: "Anti-DDoS included on the VPS range.",
    network: "US catalog. City for this starting rate: " + unknown + ". Unlimited transfer, 500 Mbps for listed VPS-1.",
    transfer: Infinity, games: true,
    policy: "Gaming is a listed use case. Confirm whether your plan has the game-specific profiles you need.",
    pricing: "https://us.ovhcloud.com/vps/", details: "https://www.ovhcloud.com/en/vps/ddos-protected-vps/"
  },
  {
    name: "DataPacket.net", price: 6.99, currency: "USD", priceNote: "VServer 1 GB: $6.99 monthly; advertised $5.24/mo with 12-month payment.",
    mitigation: unknown, gbps: null, mode: "included", modeNote: "Always-on network-level mitigation.",
    network: "US data center. City: " + unknown + ". Unlimited transfer, 1 Gbps port.",
    transfer: Infinity, games: false,
    policy: "Provider advertises light gaming starting with the listed 2 GB tier. Entry-plan game allowance: not stated.",
    pricing: "https://portal.datapacket.net/store/vps-hosting", details: "https://datapacket.net/vps-hosting/"
  },
  {
    name: "BuyVM", price: 6.50, currency: "USD", priceNote: "Slice 1024: $3.50/mo + $3.00/mo for one filtered IPv4. Slice 512 is $24/year before protection. Availability varies.",
    mitigation: "3,500+ Gbps and 700+ Mpps advertised on protection page. VPS page shows a different Gbps figure.",
    gbps: null, mode: "add-on", modeNote: "Order a separate protected IPv4 and use it for the service.",
    network: "Las Vegas and New York. Unmetered transfer on Slice 1024. Entry port limit: " + unknown + ".",
    transfer: Infinity, games: true,
    policy: "Provider cites Minecraft use and UDP filtering. Game-specific port rules: not stated.",
    pricing: "https://buyvm.net/kvm-dedicated-server-slices", details: "https://buyvm.net/ddos-protection/"
  },
  {
    name: "BrainHost", price: 7.99, currency: "USD", priceNote: "Nano US-West, listed monthly price.",
    mitigation: "10 Tbps global capacity. Up to 500 Gbps and 100 Mpps as stated by provider.",
    gbps: 500, mode: "included", modeNote: "Always-on protection advertised on all VPS plans.",
    network: "US-West. City and port limit: " + unknown + ". Entry plan: 1 TB/mo.",
    transfer: 1, games: true, policy: "Minecraft, CS2, Rust and ARK are named. Game-specific port rules: not stated.",
    pricing: "https://brainhost.ai/pricing", details: "https://brainhost.ai/vps-hosting/ddos-protected-vps"
  },
  {
    name: "vShield", price: 12.99, currency: "USD", priceNote: "VPS-S listed monthly USD price.",
    mitigation: unknown, gbps: null, mode: "included", modeNote: "Active from provisioning.",
    network: "New York. Unmetered transfer at 1 Gbps on the listed VPS-S plan.",
    transfer: Infinity, games: true, policy: "FiveM, Rust and Minecraft are listed use cases. Game-specific port rules: not stated.",
    pricing: "https://www.vshield.com/vps-usa/", details: "https://www.vshield.com/vps-anti-ddos/"
  },
  {
    name: "Evolution Host", price: 5.00, currency: "EUR", priceNote: "Starter monthly advertised price. Confirm city-specific availability.",
    mitigation: "EvoShield Level 1. Gbps and PPS: " + unknown + " for this tier.",
    gbps: null, mode: "included", modeNote: "EvoShield Level 1 included with Starter.",
    network: "Dallas is referenced in plan notes. Starter lists 10 TB/mo and a 1 Gbps port, subject to location.",
    transfer: 10, games: true,
    policy: "Provider documents game use and has a separate Game VPS product. Starter game-specific profiles: not stated.",
    pricing: "https://evolution-host.com/vps-hosting.php/", details: "https://evolution-host.com/vps-game.php"
  }
];

const labels = [
  "Provider", "Entry price", "DDoS spec", "Protection mode",
  "Location and bandwidth", "Game server limits", "Verified date"
];
const controls = Object.fromEntries(["price", "game", "mode", "sort"].map(key => [key, document.getElementById(key)]));
const body = document.querySelector("#plans tbody");
const exportButton = document.getElementById("export");
const dataPacketAffiliate = body.querySelector("[data-datapacket-affiliate]");
const modeLabel = plan => plan.mode === "add-on" ? "Paid add-on" : "Included";
const priceText = plan => `${plan.currency} ${plan.price.toFixed(2)}/mo`;
const byPrice = (a, b) => Number(a.currency !== "USD") - Number(b.currency !== "USD")
  || a.price - b.price || a.name.localeCompare(b.name);

function filteredPlans() {
  const p = controls.price.value;
  const g = controls.game.value;
  const m = controls.mode.value;
  const s = controls.sort.value;
  const inBudget = plan => {
    if (p === "all") return true;
    if (p === "eur") return plan.currency === "EUR";
    if (plan.currency !== "USD") return false;
    if (p === "low") return plan.price < 5;
    if (p === "mid") return plan.price >= 5 && plan.price < 10;
    return plan.price >= 10;
  };
  return plans.filter(plan => inBudget(plan)
    && (g === "all" || plan.games === (g === "yes"))
    && (m === "all" || plan.mode === m))
    .sort((a, b) => {
      if (s === "ddos") return (b.gbps ?? -1) - (a.gbps ?? -1) || byPrice(a, b);
      if (s === "traffic") return Number(b.transfer > a.transfer) - Number(a.transfer > b.transfer) || byPrice(a, b);
      if (s === "gaming") return Number(b.games) - Number(a.games) || byPrice(a, b);
      return byPrice(a, b);
    });
}

function cells(plan) {
  return [
    [plan.name], [priceText(plan), plan.priceNote], [plan.mitigation],
    [modeLabel(plan), plan.modeNote], [plan.network], [plan.policy], [reviewDate]
  ];
}

function externalLink(text, url) {
  const link = document.createElement("a");
  link.textContent = text;
  link.href = url;
  link.target = "_blank";
  link.rel = "noopener noreferrer";
  return link;
}

function render() {
  const visible = filteredPlans();
  body.replaceChildren(...visible.map(plan => {
    const row = document.createElement("tr");
    cells(plan).forEach(([value, detail], index) => {
      const cell = row.insertCell();
      cell.dataset.label = labels[index];
      const wrap = document.createElement("div");
      const valueNode = document.createElement("span");
      valueNode.textContent = value;
      if (index === 3) valueNode.className = `badge ${plan.mode}`;
      wrap.append(valueNode);
      if (detail) {
        const note = document.createElement("small");
        note.textContent = detail;
        wrap.append(note);
      }
      if (index === 6) {
        wrap.append(document.createElement("br"), externalLink("Official pricing", plan.pricing),
          document.createElement("br"), externalLink("Protection details", plan.details));
        if (plan.name === "DataPacket.net" && dataPacketAffiliate) {
          const disclosure = document.createElement("small");
          disclosure.textContent = "We may earn a commission if you buy through this link.";
          wrap.append(document.createElement("br"), dataPacketAffiliate.cloneNode(true), disclosure);
        }
      }
      cell.append(wrap);
    });
    return row;
  }));
  document.getElementById("count").textContent = `${visible.length} of ${plans.length} providers`;
  document.getElementById("empty").hidden = visible.length !== 0;
  exportButton.disabled = visible.length === 0;
}

function compareCsv(rows) {
  const safe = value => `"${String(value).replaceAll('"', '""')}"`;
  const values = rows.map(plan => {
    const data = cells(plan).map(parts => parts.join(" | "));
    data[6] = [reviewDate, plan.pricing, plan.details].join(" | ");
    return data;
  });
  return "\uFEFF" + [labels, ...values].map(row => row.map(safe).join(",")).join("\r\n") + "\r\n";
}

exportButton.addEventListener("click", () => {
  const url = URL.createObjectURL(new Blob([compareCsv(filteredPlans())], { type: "text/csv;charset=utf-8" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = "ddos-protected-vps.csv";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 5000);
});
Object.values(controls).forEach(select => select.addEventListener("change", render));
document.getElementById("reset").addEventListener("click", () => {
  Object.values(controls).forEach(select => { select.selectedIndex = 0; });
  render();
});
render();
