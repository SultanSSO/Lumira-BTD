import { Suspense } from "react";

import { KatalogClient } from "./KatalogClient";

export const metadata = {
  title: "Katalog program studi UGM",
  description:
    "Jelajahi seluruh program sarjana dan sarjana terapan UGM: mata kuliah per semester, profil minat, dan jalur masuk.",
};

export default function KatalogPage() {
  return (
    <Suspense fallback={<div className="container-page py-20 text-sm text-muted">Memuat katalog…</div>}>
      <KatalogClient />
    </Suspense>
  );
}
