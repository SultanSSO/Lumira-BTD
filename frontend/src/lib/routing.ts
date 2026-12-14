export function pathForStep(step: string): string {
  if (step === "consent" || step === "profile") return "/mulai";
  if (step.startsWith("test:")) return `/tes/${step.split(":")[1]}`;
  return "/hasil";
}
