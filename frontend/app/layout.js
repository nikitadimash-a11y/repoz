import "./globals.css";

export const metadata = {
  title: "Оборудование колледжа",
  description: "Учёт учебного оборудования",
};

export default function RootLayout({ children }) {
  return (
    <html lang="ru">
      <body>{children}</body>
    </html>
  );
}
