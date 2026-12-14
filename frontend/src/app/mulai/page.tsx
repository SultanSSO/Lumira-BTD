"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useMemo, useState } from "react";

import { clientApi } from "@/lib/api";
import { pathForStep } from "@/lib/routing";
import type { UserState } from "@/lib/types";

const SUBJECTS_BY_TRACK: Record<string, string[]> = {
  MIPA: ["Matematika", "Fisika", "Kimia", "Biologi", "Bahasa Indonesia", "Bahasa Inggris"],
  IPS: ["Matematika", "Ekonomi", "Sosiologi", "Geografi", "Sejarah", "Bahasa Indonesia", "Bahasa Inggris"],
  Bahasa: ["Matematika", "Bahasa Indonesia", "Bahasa Inggris", "Sejarah", "Sosiologi", "Ekonomi"],
  SMK: ["Matematika", "Bahasa Indonesia", "Bahasa Inggris", "Kompetensi Keahlian"],
};

const PROVINCES = [
  "Aceh", "Sumatera Utara", "Sumatera Barat", "Riau", "Kepulauan Riau", "Jambi", "Bengkulu",
  "Sumatera Selatan", "Kepulauan Bangka Belitung", "Lampung", "Banten", "DKI Jakarta",
  "Jawa Barat", "Jawa Tengah", "DI Yogyakarta", "Jawa Timur", "Bali", "Nusa Tenggara Barat",
  "Nusa Tenggara Timur", "Kalimantan Barat", "Kalimantan Tengah", "Kalimantan Selatan",
  "Kalimantan Timur", "Kalimantan Utara", "Sulawesi Utara", "Sulawesi Tengah", "Sulawesi Selatan",
  "Sulawesi Tenggara", "Gorontalo", "Sulawesi Barat", "Maluku", "Maluku Utara", "Papua",
  "Papua Barat", "Papua Tengah", "Papua Pegunungan", "Papua Selatan", "Papua Barat Daya",
];

const STEPS = [
  { key: "profile", label: "Profil" },
  { key: "riasec", label: "Minat" },
  { key: "bigfive", label: "Kepribadian" },
  { key: "clusters", label: "Mata kuliah" },
  { key: "results", label: "Hasil" },
];

export default function OnboardingPage() {
  const router = useRouter();
  const [state, setState] = useState<UserState | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  const [birthYear, setBirthYear] = useState(2008);
  const [privacy, setPrivacy] = useState(false);
  const [parental, setParental] = useState(false);

  const [nickname, setNickname] = useState("");
  const [schoolName, setSchoolName] = useState("");
  const [schoolType, setSchoolType] = useState<"SMA" | "SMK" | "MA">("SMA");
  const [track, setTrack] = useState("MIPA");
  const [province, setProvince] = useState("");
  const [kelas, setKelas] = useState("12");
  const [grades, setGrades] = useState<Record<string, string>>({});

  useEffect(() => {
    clientApi<UserState>("/api/auth/me")
      .then((data) => {
        setState(data);
        if (data.user.birth_year) setBirthYear(data.user.birth_year);
        if (data.profile.completed) {
          setNickname(data.profile.nickname);
          setSchoolName(data.profile.school_name);
          setSchoolType(data.profile.school_type);
          setTrack(data.profile.track);
          setProvince(data.profile.province);
          setKelas(data.profile.kelas);
          setGrades(
            Object.fromEntries(Object.entries(data.profile.grades).map(([key, value]) => [key, String(value)])),
          );
        }
      })
      .catch(() => router.replace("/masuk"))
      .finally(() => setLoading(false));
  }, [router]);

  const underage = useMemo(() => new Date().getFullYear() - birthYear < 18, [birthYear]);
  const subjectList = SUBJECTS_BY_TRACK[schoolType === "SMK" ? "SMK" : track] ?? SUBJECTS_BY_TRACK.MIPA;

  async function submitConsent(event: React.FormEvent) {
    event.preventDefault();
    setSaving(true);
    setError("");
    try {
      const data = await clientApi<UserState>("/api/auth/consent", {
        method: "POST",
        body: JSON.stringify({ privacy, parental, birth_year: birthYear }),
      });
      setState(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal menyimpan persetujuan");
    } finally {
      setSaving(false);
    }
  }

  async function submitProfile(event: React.FormEvent) {
    event.preventDefault();
    setSaving(true);
    setError("");
    try {
      const numericGrades = Object.fromEntries(
        Object.entries(grades)
          .filter(([, value]) => value !== "")
          .map(([key, value]) => [key, Number(value)]),
      );
      const data = await clientApi<UserState>("/api/profile", {
        method: "PUT",
        body: JSON.stringify({
          nickname,
          school_name: schoolName,
          school_type: schoolType,
          track,
          province,
          kelas,
          grades: numericGrades,
          birth_year: birthYear,
          parental,
        }),
      });
      setState(data);
      router.push(pathForStep(data.next_step));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal menyimpan profil");
    } finally {
      setSaving(false);
    }
  }

  function switchSchoolType(next: "SMA" | "SMK" | "MA") {
    setSchoolType(next);
    if (next === "SMK") setTrack("Rekayasa Perangkat Lunak");
    else if (track.length > 12) setTrack("MIPA");
  }

  if (loading) {
    return <div className="container-page py-24 text-sm text-muted">Menyiapkan halaman…</div>;
  }

  if (!state) return null;

  const consentNeeded = !state.user.consented;
  const profileDone = state.profile.completed;

  return (
    <div className="container-page grid gap-12 py-12 lg:grid-cols-[minmax(0,1fr)_320px]">
      <div>
        <p className="eyebrow">{consentNeeded ? "Sebelum mulai" : profileDone ? "Profilmu" : "Langkah 1 dari 4"}</p>
        <h1 className="mt-4 font-display text-4xl font-semibold leading-tight sm:text-5xl">
          {consentNeeded ? "Beberapa hal yang perlu kamu tahu." : "Kenalan dulu, yuk."}
        </h1>

        {consentNeeded ? (
          <form onSubmit={submitConsent} className="mt-8 max-w-2xl space-y-6">
            <div className="card p-6">
              <h2 className="font-display text-xl font-semibold">Data yang kami simpan</h2>
              <ul className="mt-3 space-y-2 text-sm leading-6 text-ink/75">
                <li>• Nama panggilan, jenis sekolah, jurusan, kelas, dan provinsi.</li>
                <li>• Nilai rapor per mata pelajaran yang kamu isi sendiri.</li>
                <li>• Jawaban tes dan riwayat rekomendasi.</li>
              </ul>
              <p className="mt-4 border-t border-line pt-3 text-xs leading-5 text-muted">
                Kami tidak meminta NISN, alamat rumah, nomor HP, atau data sensitif lain. Data tidak dijual
                dan tidak dibagikan ke pihak ketiga. Kamu bisa menghapus akun beserta seluruh datanya kapan
                saja dari halaman Akun.
              </p>
            </div>

            <div>
              <label className="label" htmlFor="birth-year">Tahun lahir</label>
              <select
                id="birth-year"
                className="field max-w-xs"
                value={birthYear}
                onChange={(event) => setBirthYear(Number(event.target.value))}
              >
                {Array.from({ length: 10 }, (_, index) => 2003 + index).reverse().map((year) => (
                  <option key={year} value={year}>{year}</option>
                ))}
              </select>
              <p className="mt-2 text-xs leading-5 text-muted">
                Kami menanyakan tahun lahir untuk menentukan apakah diperlukan izin orang tua/wali sesuai
                UU PDP. Tahun lahir tidak ditampilkan ke publik.
              </p>
            </div>

            <label className="flex cursor-pointer items-start gap-3 text-sm leading-6 text-ink/80">
              <input
                type="checkbox"
                checked={privacy}
                onChange={(event) => setPrivacy(event.target.checked)}
                className="mt-1 h-4 w-4 accent-clay"
              />
              <span>
                Saya sudah membaca dan menyetujui{" "}
                <Link href="/privasi" className="font-medium text-clay underline underline-offset-2">Kebijakan Privasi</Link>{" "}
                dan{" "}
                <Link href="/syarat" className="font-medium text-clay underline underline-offset-2">Syarat Penggunaan</Link>.
              </span>
            </label>

            {underage ? (
              <label className="flex cursor-pointer items-start gap-3 text-sm leading-6 text-ink/80">
                <input
                  type="checkbox"
                  checked={parental}
                  onChange={(event) => setParental(event.target.checked)}
                  className="mt-1 h-4 w-4 accent-clay"
                />
                <span>
                  Saya berusia di bawah 18 tahun dan sudah mendapatkan izin dari orang tua/wali untuk
                  menggunakan layanan ini.
                </span>
              </label>
            ) : null}

            {error ? <p className="border border-clay/30 bg-clay/5 px-3 py-2 text-xs text-clay">{error}</p> : null}

            <button
              type="submit"
              disabled={saving || !privacy || (underage && !parental)}
              className="btn btn-primary"
            >
              {saving ? "Menyimpan…" : "Setuju dan lanjut"}
            </button>
          </form>
        ) : (
          <form onSubmit={submitProfile} className="mt-8 max-w-2xl space-y-6">
            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label className="label" htmlFor="nickname">Nama panggilan</label>
                <input
                  id="nickname"
                  required
                  maxLength={80}
                  value={nickname}
                  onChange={(event) => setNickname(event.target.value)}
                  placeholder="Rani"
                  className="field"
                />
              </div>
              <div>
                <label className="label" htmlFor="school-name">Nama sekolah</label>
                <input
                  id="school-name"
                  value={schoolName}
                  onChange={(event) => setSchoolName(event.target.value)}
                  placeholder="SMA Negeri 1 Yogyakarta"
                  className="field"
                />
              </div>
            </div>

            <div className="grid gap-4 sm:grid-cols-3">
              <div>
                <label className="label" htmlFor="school-type">Jenis sekolah</label>
                <select
                  id="school-type"
                  className="field"
                  value={schoolType}
                  onChange={(event) => switchSchoolType(event.target.value as "SMA" | "SMK" | "MA")}
                >
                  <option value="SMA">SMA</option>
                  <option value="SMK">SMK</option>
                  <option value="MA">MA</option>
                </select>
              </div>
              <div>
                <label className="label" htmlFor="track">{schoolType === "SMK" ? "Jurusan SMK" : "Jurusan"}</label>
                {schoolType === "SMK" ? (
                  <input
                    id="track"
                    required
                    value={track}
                    onChange={(event) => setTrack(event.target.value)}
                    placeholder="Rekayasa Perangkat Lunak"
                    className="field"
                  />
                ) : (
                  <select id="track" className="field" value={track} onChange={(event) => setTrack(event.target.value)}>
                    <option value="MIPA">MIPA / IPA</option>
                    <option value="IPS">IPS</option>
                    <option value="Bahasa">Bahasa</option>
                  </select>
                )}
              </div>
              <div>
                <label className="label" htmlFor="kelas">Kelas</label>
                <select id="kelas" className="field" value={kelas} onChange={(event) => setKelas(event.target.value)}>
                  <option value="10">10</option>
                  <option value="11">11</option>
                  <option value="12">12</option>
                </select>
              </div>
            </div>

            <div>
              <label className="label" htmlFor="province">Provinsi sekolah (opsional)</label>
              <select id="province" className="field sm:max-w-sm" value={province} onChange={(event) => setProvince(event.target.value)}>
                <option value="">Pilih provinsi</option>
                {PROVINCES.map((item) => (
                  <option key={item} value={item}>{item}</option>
                ))}
              </select>
            </div>

            <div className="border border-line bg-card p-6">
              <h2 className="font-display text-xl font-semibold">Nilai rapor</h2>
              <p className="mt-1 text-xs leading-5 text-muted">
                Isi rata-rata nilai rapor terakhir (skala 0–100). Boleh dikosongkan jika belum ada; komponen
                akademik akan dihitung dari mapel yang tersedia.
              </p>
              <div className="mt-5 grid gap-4 sm:grid-cols-2">
                {subjectList.map((subject) => (
                  <div key={subject}>
                    <label className="label" htmlFor={`grade-${subject}`}>{subject}</label>
                    <input
                      id={`grade-${subject}`}
                      type="number"
                      min={0}
                      max={100}
                      step={1}
                      value={grades[subject] ?? ""}
                      onChange={(event) => setGrades({ ...grades, [subject]: event.target.value })}
                      placeholder="85"
                      className="field"
                    />
                  </div>
                ))}
              </div>
            </div>

            {error ? <p className="border border-clay/30 bg-clay/5 px-3 py-2 text-xs text-clay">{error}</p> : null}

            <div className="flex flex-wrap items-center gap-3">
              <button type="submit" disabled={saving} className="btn btn-primary">
                {saving ? "Menyimpan…" : profileDone ? "Simpan perubahan" : "Simpan dan mulai tes"}
              </button>
              {profileDone ? (
                <Link href="/hasil" className="btn btn-ghost">Lihat hasil terakhir</Link>
              ) : null}
            </div>
          </form>
        )}
      </div>

      <aside className="space-y-6">
        <div className="card p-5">
          <p className="eyebrow">Progres</p>
          <ol className="mt-4 space-y-1">
            {STEPS.map((step, index) => {
              const done =
                step.key === "profile"
                  ? profileDone
                  : step.key === "results"
                    ? Object.values(state.tests).every((test) => test.completed)
                    : state.tests[step.key as keyof typeof state.tests]?.completed;
              return (
                <li key={step.key} className="flex items-center gap-3 border-t border-line/70 py-2.5 text-sm first:border-t-0">
                  <span
                    className={`flex h-6 w-6 items-center justify-center rounded-full text-[10px] font-semibold ${
                      done ? "bg-sage text-white" : "border border-line text-muted"
                    }`}
                  >
                    {done ? "✓" : index + 1}
                  </span>
                  <span className={done ? "text-ink/60 line-through decoration-line" : "text-ink/80"}>{step.label}</span>
                </li>
              );
            })}
          </ol>
        </div>

        <div className="card p-5">
          <p className="eyebrow">Privasi</p>
          <p className="mt-3 text-xs leading-6 text-muted">
            Data profil dipakai untuk menghitung rekomendasi. Nilai rapor tidak ditampilkan di halaman
            berbagi. Kamu bisa menghapus akun dan seluruh data kapan saja.
          </p>
        </div>
      </aside>
    </div>
  );
}
