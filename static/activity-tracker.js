/*
 * JourneyQuest activity tracker.
 * on the page (tab visible + recent mouse/keyboard/scroll activity)
 * and sends them to /api/activity so the dashboard can show them.
 */
(function () {
    "use strict";

    const SECTIONS = [
        ["/roadmap", "roadmap"],
        ["/college", "college"],
        ["/scholarship", "scholarship"],
        ["/assistant", "assistant"]
    ];

    const path = window.location.pathname;
    const match = SECTIONS.find(
        ([prefix]) => path === prefix || path.startsWith(prefix + "/") ||
                      path.startsWith(prefix + "s")
    );

    if (!match) {
        return;
    }

    const section = match[1];
    const IDLE_LIMIT_MS = 2 * 60 * 1000;   // stop counting after 2 min idle
    const SEND_EVERY_SECONDS = 30;

    let pending = 0;
    let lastInput = Date.now();

    ["mousemove", "keydown", "scroll", "click", "touchstart"].forEach((name) => {
        window.addEventListener(name, () => {
            lastInput = Date.now();
        }, { passive: true });
    });

    function send(useBeacon) {
        if (pending < 1) {
            return;
        }

        const seconds = Math.min(pending, 300);
        pending -= seconds;

        const body = JSON.stringify({ section: section, seconds: seconds });

        if (useBeacon && navigator.sendBeacon) {
            navigator.sendBeacon(
                "/api/activity",
                new Blob([body], { type: "application/json" })
            );
            return;
        }

        fetch("/api/activity", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: body,
            keepalive: true,
            credentials: "same-origin"
        }).catch(() => {});
    }

    let sinceLastSend = 0;

    setInterval(() => {
        const active =
            !document.hidden && Date.now() - lastInput < IDLE_LIMIT_MS;

        if (!active) {
            return;
        }

        pending += 1;
        sinceLastSend += 1;

        if (sinceLastSend >= SEND_EVERY_SECONDS) {
            sinceLastSend = 0;
            send(false);
        }
    }, 1000);

    // Save the remaining time when the student leaves or switches tabs.
    document.addEventListener("visibilitychange", () => {
        if (document.hidden) {
            send(true);
        }
    });

    window.addEventListener("pagehide", () => send(true));
})();