import React, { useState } from "react"
import { Container, Hero, Services, BarberSelector, ScheduleWidget, CTA, LanguageSwitcher, Footer, NavLinks } from "./components"

export default function App() {
  const [lang, setLang] = useState<"ru" | "az" | "en">("az")

  const translations = {
    az: {
      heroTitle: "Baku Barber Shop",
      heroSubtitle: "Premium men's grooming with copper & gold aesthetics",
      servicesTitle: "Services",
      bookTitle: "Book your visit",
      bookSubtitle: "Select a service, master, and time slot",
      scheduleTitle: "Schedule",
      locationTitle: "Choose location",
      barberTitle: "Select master",
      copperGold: "Copper & Gold",
      azn: "AZN",
      navPilates: "Pilates Studio",
      navCoffee: "Ember Bloom",
      receiptTitle: "Your Receipt",
      receiptSubmit: "Send to Telegram",
    },
    ru: {
      heroTitle: "Баршоп Баку",
      heroSubtitle: "Премиальный уход за мужчинами в медном и золотом стиле",
      servicesTitle: "Услуги",
      bookTitle: "Запишитесь",
      bookSubtitle: "Выберите услугу, мастера и время",
      scheduleTitle: "Расписание",
      locationTitle: "Выберите локацию",
      barberTitle: "Выберите мастера",
      copperGold: "Медь и золото",
      azn: "AZN",
      navPilates: "Pilates-студия",
      navCoffee: "Ember Bloom",
      receiptTitle: "Ваш чек",
      receiptSubmit: "Отправить в Telegram",
    },
    en: {
      heroTitle: "Baku Barber Shop",
      heroSubtitle: "Premium men's grooming with copper & gold aesthetics",
      servicesTitle: "Services",
      bookTitle: "Book your visit",
      bookSubtitle: "Select a service, master, and time slot",
      scheduleTitle: "Schedule",
      locationTitle: "Choose location",
      barberTitle: "Select master",
      copperGold: "Copper & Gold",
      azn: "AZN",
      navPilates: "Pilates Studio",
      navCoffee: "Ember Bloom",
      receiptTitle: "Your Receipt",
      receiptSubmit: "Send to Telegram",
    },
  }

  const t = (key: keyof typeof translations.az) => translations[lang][key]

  return (
    <Container>
      <Hero copperGold={t("copperGold")} />
      <Services services={servicesData} t={t} />
      <BarberSelector t={t} />
      <ScheduleWidget t={t} />
      <NavLinks azLink="/demos/pilates-baku/" coffeeLink="/" pilatesLabel={t("navPilates")} coffeeLabel={t("navCoffee")} />
      <LanguageSwitcher lang={lang} setLang={setLang} />
      <CTA t={t} />
      <Footer />
    </Container>
  )
}

const servicesData = [
  { id: 1, name: "Men's haircut", price: "25–35", time: "30 min", features: ["Hot towel", "Shampoo", "Style"] },
  { id: 2, name: "Beard modeling", price: "15–20", time: "20 min", features: ["Trimming", "Shaping", "Hot towel"] },
  { id: 3, name: "Royal straight razor shave", price: "25", time: "35 min", features: ["Pre-shave oil", "Lather", "Cool finish"] },
  { id: 4, name: "Combo care package", price: "45", time: "60 min", features: ["Haircut + beard trim + shave", "Complimentary drink"] },
]