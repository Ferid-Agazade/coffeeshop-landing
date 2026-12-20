import { MotionConfig } from "framer-motion";
import { CartDrawer } from "./components/CartDrawer";
import { CustomizePanel } from "./components/CustomizePanel";
import { Footer } from "./components/Footer";
import { Header } from "./components/Header";
import { Hero } from "./components/Hero";
import { MenuLedger } from "./components/MenuLedger";
import { Reservation } from "./components/Reservation";
import { RoastPassport } from "./components/RoastPassport";
import { CartProvider } from "./context/CartContext";

export default function App() {
  return (
    <MotionConfig reducedMotion="user">
      <CartProvider>
        <Header />
        <main>
          <Hero />
          <MenuLedger />
          <RoastPassport />
          <Reservation />
        </main>
        <Footer />
        <CustomizePanel />
        <CartDrawer />
      </CartProvider>
    </MotionConfig>
  );
}
