import React, { useState } from "react"
import { Container, Hero, Features, Pricing, Location, CTA, Footer, NavLinks } from "./components"

export default function App() {
  const [lang, setLang] = useState<"ru" | "az" | "en">("az")

  const translations = {
    az: {
      heroTitle: "Premium Pilates Studio in Baku",
      heroSubtitle: "Reformer sessions, group classes and individual programs",
      ctaTitle: "Book your first session",
      ctaSubtitle: "We'll contact you via Telegram",
      scheduleTitle: "Schedule",
      locationTitle: "Choose location",
      navBarber: "Barber Shop",
      navCoffee: "Ember Bloom",
    },
    ru: {
      heroTitle: "Премиальный пилатес-студио в Баку",
      heroSubtitle: "Реформерные занятия, групповые сессии и индивидуальные программы",
      ctaTitle: "Запишите первую сессию",
      ctaSubtitle: "Мы свяжемся с вами в Telegram",
      scheduleTitle: "Расписание",
      locationTitle: "Выберите локацию",
      navBarber: "Барбершоп",
      navCoffee: "Ember Bloom",
    },
    en: {
      heroTitle: "Premium Pilates Studio in Baku",
      heroSubtitle: "Reformer sessions, group classes and individual programs",
      ctaTitle: "Book your first session",
      ctaSubtitle: "We'll contact you via Telegram",
      scheduleTitle: "Schedule",
      locationTitle: "Choose location",
      navBarber: "Barber Shop",
      navCoffee: "Ember Bloom",
    },
  }

  const t = (key: keyof typeof translations.az) => translations[lang][key]

  return (
    <Container>
      <Hero>
        <h1>{t("heroTitle")}</h1>
        <p>{t("heroSubtitle")}</p>
      </Hero>

      <Features />

      <Pricing>

        <Plan name="Start" price="$150 / 250 AZN" mostPopular={false}>
          <Feature>5 sessions/month</Feature>
          <Feature>Book via Telegram</Feature>
          <Feature>All locations access</Feature>
        </Plan>
        <Plan name="Business" price="$250 / 425 AZN" mostPopular={true}>
          <Feature>Unlimited sessions</Feature>
          <Feature>Personal program</Feature>
          <Feature>Tea and clean water</Feature>
        </Plan>
        <Plan name="Pro" price="$400 / 680 AZN">
          <Feature>Personal trainers</Feature>
          <Feature>Progress reports</Feature>
          <Feature>Weekly progress reports</Feature>
        </Plan>
      </Pricing>

      <Location>
        <h3>{t("locationTitle")}</h3>
        <div>
          <div>Port Baku</div>
          <div>White City</div>
          <div>Nizami Street</div>
        </div>
      </Location>

      <NavLinks azLink={`/demos/barbershop-baku/`} coffeeLink="/" />

      <CTA>
        <h3>{t("ctaTitle")}</h3>
        <p>{t("ctaSubtitle")}</p>
        <button onClick={() => alert("Telegram request sent!")}>Send Request to Telegram</button>
      </CTA>
    </Container>
  )
}