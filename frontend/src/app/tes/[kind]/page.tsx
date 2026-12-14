import { notFound } from "next/navigation";

import { TestRunner } from "@/components/TestRunner";
import type { TestKind } from "@/lib/types";

const KINDS: TestKind[] = ["riasec", "bigfive", "clusters"];

export const metadata = { title: "Tes" };

export default async function TestPage({ params }: { params: Promise<{ kind: string }> }) {
  const { kind } = await params;
  if (!KINDS.includes(kind as TestKind)) notFound();
  return <TestRunner kind={kind as TestKind} />;
}
