export const dynamic = "force-dynamic";

const API = process.env.BACKEND_INTERNAL_URL || "http://app:8000";

const STATUS = {
  available: { text: "Свободно", cls: "ok" },
  in_use: { text: "Выдано", cls: "use" },
  in_repair: { text: "В ремонте", cls: "repair" },
};

function picture(name) {
  const n = name.toLowerCase();
  if (n.includes("проектор")) return "/images/projector.jpg";
  if (n.includes("ноутбук")) return "/images/laptop.jpg";
  if (n.includes("принтер")) return "/images/printer.jpg";
  return "/images/default.svg";
}

async function getEquipment() {
  try {
    const res = await fetch(`${API}/equipment`, { cache: "no-store" });
    if (!res.ok) return { items: [], error: `API ответил кодом ${res.status}` };
    return { items: await res.json(), error: null };
  } catch (e) {
    return { items: [], error: "API недоступен: " + e.message };
  }
}

export default async function Home() {
  const { items, error } = await getEquipment();
  return (
    <main>
      <header>
        <h1>Оборудование колледжа</h1>
        <p>Список учебного оборудования. Данные приходят из API ({API}) и хранятся в PostgreSQL.</p>
      </header>
      {error && <div className="error">{error}</div>}
      {!error && items.length === 0 && <p>Оборудования пока нет.</p>}
      <section className="grid">
        {items.map((item) => {
          const s = STATUS[item.status] || { text: item.status, cls: "" };
          return (
            <article key={item.id} className="card">
              <img src={picture(item.name)} alt={item.name} />
              <div className="body">
                <h2>{item.name}</h2>
                <p className="inv">Инв. № {item.inventory_number}</p>
                <span className={`badge ${s.cls}`}>{s.text}</span>
                <p className="id">id: {item.id}</p>
              </div>
            </article>
          );
        })}
      </section>
      <footer>Всего записей: {items.length}</footer>
    </main>
  );
}
