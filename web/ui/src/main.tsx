import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { MantineProvider, createTheme } from "@mantine/core";
import { Notifications } from "@mantine/notifications";
import "@mantine/core/styles.css";
import "@mantine/notifications/styles.css";
import "./index.css";
import App from "./App";

// stack-glass / tactile: black #040404, one signal red #FF3B30, grey ramp.
const theme = createTheme({
  primaryColor: "signal",
  colors: {
    signal: [
      "#fff0ee",
      "#ffdedb",
      "#ffbfb8",
      "#ff9a90",
      "#ff7366",
      "#ff5245",
      "#ff3b30",
      "#e02a20",
      "#b82018",
      "#8f1811",
    ],
  },
  primaryShade: 6,
  defaultRadius: "lg",
  radius: { xs: "6px", sm: "9px", md: "13px", lg: "16px", xl: "20px" },
  fontFamily:
    "Geist, Inter, -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Noto Sans CJK SC', 'Microsoft YaHei', sans-serif",
  fontFamilyMonospace:
    "'Geist Mono', ui-monospace, SFMono-Regular, 'JetBrains Mono', Menlo, monospace",
  headings: { fontWeight: "600" },
});

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <MantineProvider defaultColorScheme="dark" theme={theme}>
      <Notifications position="bottom-center" limit={3} autoClose={4200} />
      <App />
    </MantineProvider>
  </StrictMode>,
);