"use client";

import { useState, useMemo, FormEvent } from "react";
import Image from "next/image";
import { LanguageSwitcher, LangCode } from "../components/LanguageSwitcher";
import { getDict } from "../lib/i18n";

const BACKEND_URL =
  process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000";

const SKIN_TYPES = [
  { key: "normal", labelKey: "skin_normal", fallback: "Normal" },
  { key: "dry", labelKey: "skin_dry", fallback: "Kuru" },
  { key: "oily", labelKey: "skin_oily", fallback: "Yağlı" },
  { key: "combination", labelKey: "skin_combination", fallback: "Karma" },
  { key: "sensitive", labelKey: "skin_sensitive", fallback: "Hassas" },
];

const PROBLEMS = [
  { key: "acne", labelKey: "problem_acne", fallback: "Akne / sivilce" },
  {
    key: "blackheads",
    labelKey: "problem_blackheads",
    fallback: "Siyah nokta",
  },
  { key: "redness", labelKey: "problem_redness", fallback: "Kızarıklık" },
  {
    key: "dryness",
    labelKey: "problem_dryness",
    fallback: "Kuruluk / pullanma",
  },
  { key: "spots", labelKey: "problem_spots", fallback: "Leke" },
  { key: "pores", labelKey: "problem_pores", fallback: "Gözenek problemi" },
];

const GOALS = [
  {
    key: "hydration",
    labelKey: "goal_hydration",
    fallback: "Daha nemli bir cilt",
  },
  {
    key: "antiaging",
    labelKey: "goal_antiaging",
    fallback: "Anti-aging / ince çizgiler",
  },
  {
    key: "brightening",
    labelKey: "goal_brightening",
    fallback: "Leke açma / daha aydınlık görünüm",
  },
  {
    key: "acne_control",
    labelKey: "goal_acne_control",
    fallback: "Akne kontrolü",
  },
  {
    key: "pore_refining",
    labelKey: "goal_pore_refining",
    fallback: "Gözenek sıkılaştırma",
  },
];

// NOT: "Other / Diğer" seçeneği her şehir listesinde sonda yer alıyor
const COUNTRIES = [
  { code: "", name: "", dialCode: "" },
  {
    code: "TR",
    name: "Turkey",
    dialCode: "+90",
    cities: [
      "Adana",
      "Ankara",
      "Antalya",
      "Bursa",
      "Denizli",
      "Diyarbakır",
      "Eskişehir",
      "Gaziantep",
      "Istanbul",
      "Izmir",
      "Kayseri",
      "Kocaeli",
      "Konya",
      "Mersin",
      "Samsun",
      "Trabzon",
      "Other / Diğer",
    ],
  },
  {
    code: "AZ",
    name: "Azerbaijan",
    dialCode: "+994",
    cities: ["Baku", "Ganja", "Sumqayit", "Other / Diğer"],
  },
  {
    code: "GE",
    name: "Georgia",
    dialCode: "+995",
    cities: ["Tbilisi", "Batumi", "Kutaisi", "Other / Diğer"],
  },
  { code: "AM", name: "Armenia", dialCode: "+374", cities: ["Yerevan", "Other / Diğer"] },

  {
    code: "DE",
    name: "Germany",
    dialCode: "+49",
    cities: ["Berlin", "Hamburg", "Munich", "Cologne", "Other / Diğer"],
  },
  {
    code: "FR",
    name: "France",
    dialCode: "+33",
    cities: ["Paris", "Lyon", "Marseille", "Other / Diğer"],
  },
  {
    code: "NL",
    name: "Netherlands",
    dialCode: "+31",
    cities: ["Amsterdam", "Rotterdam", "Utrecht", "Other / Diğer"],
  },
  {
    code: "GB",
    name: "United Kingdom",
    dialCode: "+44",
    cities: ["London", "Manchester", "Birmingham", "Other / Diğer"],
  },
  {
    code: "ES",
    name: "Spain",
    dialCode: "+34",
    cities: ["Madrid", "Barcelona", "Valencia", "Other / Diğer"],
  },

  {
    code: "AE",
    name: "United Arab Emirates",
    dialCode: "+971",
    cities: ["Dubai", "Abu Dhabi", "Sharjah", "Other / Diğer"],
  },
  {
    code: "SA",
    name: "Saudi Arabia",
    dialCode: "+966",
    cities: ["Riyadh", "Jeddah", "Dammam", "Other / Diğer"],
  },

  {
    code: "US",
    name: "United States",
    dialCode: "+1",
    cities: ["New York", "Los Angeles", "Chicago", "Other / Diğer"],
  },
  {
    code: "CA",
    name: "Canada",
    dialCode: "+1",
    cities: ["Toronto", "Vancouver", "Montreal", "Other / Diğer"],
  },

  // ✅ Yeni eklenen ülkeler
  {
    code: "LB",
    name: "Lebanon",
    dialCode: "+961",
    cities: ["Beirut", "Tripoli", "Sidon", "Zahle", "Tyre", "Other / Diğer"],
  },
  {
    code: "IQ",
    name: "Iraq",
    dialCode: "+964",
    cities: ["Baghdad", "Erbil", "Basra", "Mosul", "Other / Diğer"],
  },
  {
    code: "SY",
    name: "Syria",
    dialCode: "+963",
    cities: ["Damascus", "Aleppo", "Homs", "Latakia", "Other / Diğer"],
  },
  {
    code: "IR",
    name: "Iran",
    dialCode: "+98",
    cities: ["Tehran", "Isfahan", "Shiraz", "Tabriz", "Mashhad", "Other / Diğer"],
  },
  {
    code: "JO",
    name: "Jordan",
    dialCode: "+962",
    cities: ["Amman", "Irbid", "Zarqa", "Aqaba", "Other / Diğer"],
  },
  {
    code: "XK",
    name: "Kosovo",
    dialCode: "+383",
    cities: ["Pristina", "Prizren", "Peja", "Gjakova", "Other / Diğer"],
  },
  {
    code: "CY",
    name: "Cyprus",
    dialCode: "+357",
    cities: ["Nicosia", "Limassol", "Larnaca", "Famagusta", "Other / Diğer"],
  },
  {
    code: "KR",
    name: "South Korea",
    dialCode: "+82",
    cities: ["Seoul", "Busan", "Incheon", "Daegu", "Other / Diğer"],
  },
  {
    code: "JP",
    name: "Japan",
    dialCode: "+81",
    cities: ["Tokyo", "Osaka", "Kyoto", "Yokohama", "Other / Diğer"],
  },
  {
    code: "RU",
    name: "Russia",
    dialCode: "+7",
    cities: ["Moscow", "Saint Petersburg", "Kazan", "Novosibirsk", "Other / Diğer"],
  },
];

export default function Home() {
  const [lang, setLang] = useState<LangCode>("tr");
  const dict: any = useMemo(() => getDict(lang), [lang]);
  const t = (key: string, fallback?: string) =>
    (dict && dict[key]) || fallback || key;

  const [name, setName] = useState("");
  const [age, setAge] = useState("");
  const [gender, setGender] = useState("");
  const [skinType, setSkinType] = useState("oily");
  const [selectedProblems, setSelectedProblems] = useState<string[]>([]);
  const [selectedGoals, setSelectedGoals] = useState<string[]>([]);
  const [lifestyle, setLifestyle] = useState("");

  const [countryCode, setCountryCode] = useState("");
  const [country, setCountry] = useState("");
  const [city, setCity] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");

  const [loading, setLoading] = useState(false);
  const [report, setReport] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  const selectedCountry =
    COUNTRIES.find((c) => c.code === countryCode) || null;

  const toggleInArray = (
    value: string,
    array: string[],
    setter: (v: string[]) => void
  ) => {
    if (array.includes(value)) setter(array.filter((v) => v !== value));
    else setter([...array, value]);
  };

  const handleCountryChange = (e: any) => {
    const code = e.target.value;
    setCountryCode(code);
    const data = COUNTRIES.find((c) => c.code === code);
    if (data) {
      setCountry(data.name);
      if (!phone || phone.startsWith("+")) setPhone(data.dialCode + " ");
      setCity("");
    }
  };

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setReport(null);

    if (!name.trim()) return setError("İsim zorunludur.");
    if (!age.trim()) return setError("Yaş zorunludur.");
    if (!gender.trim()) return setError("Cinsiyet zorunludur.");
    if (!countryCode) return setError("Ülke zorunludur.");
    // ŞEHİR ARTIK ZORUNLU DEĞİL
    if (!email.trim()) return setError("E-posta zorunludur.");
    if (!skinType.trim()) return setError("Cilt tipi zorunludur.");

    const ageNum = Number(age);
    if (isNaN(ageNum) || ageNum < 1 || ageNum > 120)
      return setError("Yaş 1–120 arasında bir sayı olmalıdır.");

    const payload = {
      name,
      age: ageNum,
      gender,
      skin_type: skinType,
      problems: selectedProblems,
      goals: selectedGoals,
      lifestyle: lifestyle || null,
      country,
      city: city || null,
      email,
      phone,
    };

    setLoading(true);
    try {
      const res = await fetch(`${BACKEND_URL}/api/plan`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "x-lang": lang },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      setReport(data);
    } catch (err: any) {
      setError("Sunucu hatası.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="page-root">
      <div style={{ maxWidth: "1200px", width: "100%" }}>
        {/* HEADER */}
        <div className="header">
          <div style={{ flex: 1 }}>
            <h1 className="header-title">
              {t("app_title", "Kişisel Cilt Bakım Asistanı")}
            </h1>
          </div>
          <div style={{ flex: 1, textAlign: "center" }}>
            <Image src="/bernlabsvg.svg" alt="logo" width={120} height={40} />
          </div>
          <div style={{ flex: 1, textAlign: "right" }}>
            <LanguageSwitcher value={lang} onChange={setLang} />
          </div>
        </div>

        {/* FORM & REPORT */}
        <div className="page-layout">
          {/* FORM */}
          <div className="card">
            <form onSubmit={handleSubmit} className="form-grid">
              {/* NAME */}
              <div>
                <label className="field-label">
                  {t("name", "İsim")}{" "}
                  <span className="field-required">*</span>
                </label>
                <input
                  className="text-input"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                />
              </div>

              {/* AGE */}
              <div>
                <label className="field-label">
                  {t("age", "Yaş")}{" "}
                  <span className="field-required">*</span>
                </label>
                <input
                  type="number"
                  min={1}
                  max={120}
                  className="text-input"
                  value={age}
                  onChange={(e) => setAge(e.target.value)}
                />
              </div>

              {/* GENDER */}
              <div>
                <label className="field-label">
                  {t("gender", "Cinsiyet")}{" "}
                  <span className="field-required">*</span>
                </label>
                <select
                  className="select-input"
                  value={gender}
                  onChange={(e) => setGender(e.target.value)}
                >
                  <option value="">Seçiniz</option>
                  <option value="female">
                    {t("gender_female", "Kadın")}
                  </option>
                  <option value="male">{t("gender_male", "Erkek")}</option>
                  <option value="other">{t("gender_other", "Diğer")}</option>
                </select>
              </div>

              {/* COUNTRY */}
              <div>
                <label className="field-label">
                  {t("country", "Ülke")}{" "}
                  <span className="field-required">*</span>
                </label>
                <select
                  className="select-input"
                  value={countryCode}
                  onChange={handleCountryChange}
                >
                  <option value="">Seçiniz</option>
                  {COUNTRIES.filter((c) => c.code).map((c) => (
                    <option key={c.code} value={c.code}>
                      {c.name}
                    </option>
                  ))}
                </select>
              </div>

              {/* CITY (Zorunlu değil) */}
              <div>
                <label className="field-label">
                  {t("city", "Şehir")}
                </label>
                {selectedCountry?.cities ? (
                  <select
                    className="select-input"
                    value={city}
                    onChange={(e) => setCity(e.target.value)}
                  >
                    <option value="">Seçiniz</option>
                    {selectedCountry.cities.map((ct) => (
                      <option key={ct} value={ct}>
                        {ct}
                      </option>
                    ))}
                  </select>
                ) : (
                  <input
                    className="text-input"
                    value={city}
                    onChange={(e) => setCity(e.target.value)}
                  />
                )}
              </div>

              {/* EMAIL */}
              <div>
                <label className="field-label">
                  {t("email", "E-posta")}{" "}
                  <span className="field-required">*</span>
                </label>
                <input
                  type="email"
                  className="text-input"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                />
              </div>

              {/* PHONE */}
              <div>
                <label className="field-label">
                  {t("phone", "Telefon")}
                </label>
                <input
                  className="text-input"
                  value={phone}
                  onChange={(e) => setPhone(e.target.value)}
                />
              </div>

              {/* SKIN TYPE */}
              <div>
                <label className="field-label">
                  {t("skin_type", "Cilt Tipi")}{" "}
                  <span className="field-required">*</span>
                </label>
                <select
                  className="select-input"
                  value={skinType}
                  onChange={(e) => setSkinType(e.target.value)}
                >
                  {SKIN_TYPES.map((st) => (
                    <option key={st.key} value={st.key}>
                      {t(st.labelKey, st.fallback)}
                    </option>
                  ))}
                </select>
              </div>

              {/* PROBLEMS */}
              <div>
                <p className="field-label">
                  {t("problems", "Cilt sorunların neler?")}
                </p>
                <div className="checkbox-list">
                  {PROBLEMS.map((p) => (
                    <label key={p.key} className="checkbox-row">
                      <input
                        type="checkbox"
                        checked={selectedProblems.includes(p.key)}
                        onChange={() =>
                          toggleInArray(
                            p.key,
                            selectedProblems,
                            setSelectedProblems
                          )
                        }
                      />
                      {t(p.labelKey, p.fallback)}
                    </label>
                  ))}
                </div>
              </div>

              {/* GOALS */}
              <div>
                <p className="field-label">
                  {t("goals", "Bakım hedeflerin neler?")}
                </p>
                <div className="checkbox-list">
                  {GOALS.map((g) => (
                    <label key={g.key} className="checkbox-row">
                      <input
                        type="checkbox"
                        checked={selectedGoals.includes(g.key)}
                        onChange={() =>
                          toggleInArray(
                            g.key,
                            selectedGoals,
                            setSelectedGoals
                          )
                        }
                      />
                      {t(g.labelKey, g.fallback)}
                    </label>
                  ))}
                </div>
              </div>

              {/* LIFESTYLE */}
              <div>
                <label className="field-label">
                  {t("lifestyle", "Eklemek istediklerin")}
                </label>
                <textarea
                  className="textarea-input"
                  rows={4}
                  value={lifestyle}
                  onChange={(e) => setLifestyle(e.target.value)}
                />
              </div>

              {error && <div className="error-box">{error}</div>}

              <button
                type="submit"
                className="primary-button"
                disabled={loading}
              >
                {loading
                  ? "Hazırlanıyor..."
                  : "Cilt bakım dosyamı oluştur"}
              </button>
            </form>
          </div>

          {/* REPORT */}
          <div className="card">
            {!report ? (
              <p className="report-placeholder">
                Formu doldurduğunda burada sonuç gözükecek.
              </p>
            ) : (
              <div className="report-root">
                <h2>{t("report_title", "Kişisel Cilt Bakım Dosyan")}</h2>
                <p>{report.intro}</p>

                <h3>{t("report_skin_summary", "Cilt Özeti")}</h3>
                <p>{report.skin_summary}</p>

                <h3>{t("report_lifestyle", "Yaşam Tarzı Önerileri")}</h3>
                <p style={{ whiteSpace: "pre-line" }}>
                  {report.lifestyle_tips}
                </p>

                <h3>{t("report_morning", "Sabah Rutini")}</h3>
                <p>{report.daily_morning_text}</p>
                <ul>
                  {report.products?.morning_routine?.map((s: any) => (
                    <li key={s.step}>
                      {s.step}. {s.type} —{" "}
                      <a href={s.product.url} target="_blank">
                        {s.product.name}
                      </a>
                    </li>
                  ))}
                </ul>

                <h3>{t("report_night", "Akşam Rutini")}</h3>
                <p>{report.daily_night_text}</p>
                <ul>
                  {report.products?.night_routine?.map((s: any) => (
                    <li key={s.step}>
                      {s.step}. {s.type} —{" "}
                      <a href={s.product.url} target="_blank">
                        {s.product.name}
                      </a>
                    </li>
                  ))}
                </ul>

                <h3>{t("report_weekly", "Haftalık Bakım")}</h3>
                <p>{report.weekly_routine}</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </main>
  );
}
