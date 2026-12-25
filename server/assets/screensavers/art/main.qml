/*
 * Picture frame screen saver (id "art"): the owner's own pictures, paintings
 * in the public domain and network folders, one at a time, each fading into
 * the next. Next and Previous on the dashboard step through them: it asks
 * every couple of seconds whether one was pressed.
 *
 * Glasshouse picks each picture (lib/art.js) and serves it from this TV, so
 * nothing here reaches past the TV. The answer also carries how long each
 * stays, how it fits the screen and when its label shows, so a change on the
 * dashboard takes effect with the next picture.
 *
 * For an OLED: the picture changes every so often, drifts slowly while it
 * is up, and its label shows for a moment after each change, in a different
 * corner each time, unless asked to stay.
 */
import QtQuick 2.4
import Eos.Window 0.1

WebOSWindow {
    id: win

    width: 1920
    height: 1080

    windowType: "_WEBOS_WINDOW_TYPE_SCREENSAVER"
    appId: "com.webos.app.screensaver"
    title: "Screen Saver"
    visible: true
    color: "#191b1e"
    Image { anchors.fill: parent; source: "file:///var/lib/tvweb/assets/art-texture.png"; fillMode: Image.Tile }

    property int level: __TVWEB_LEVEL__
    property string api: "__TVWEB_ART__"
    property string origin: api.split("/api/")[0]

    property int seconds: 600
    // The last Next or Previous taken up; -1 until the first answer says where it stands.
    property int seq: -1
    property string commandUrl: api.replace("/api/art/next", "/api/art/command") + (api.indexOf("?") === -1 ? "?" : "&") + "view=saver"
    property string fit: "fit"
    property string caption: "brief"
    property bool started: false
    property bool asking: false
    property bool polling: false
    property var askRequest: null
    property var pollRequest: null
    property real lastShown: Date.now()
    property var activeFrame: null
    property var labelFrame: null
    property bool transitioning: false
    property bool labelSettling: false
    property string shownImage: ""
    property string note: ""
    // Seconds since it started, from a random point, for the drift.
    property real t: Math.random() * 10000
    property int corner: 2
    property var shownInfo: null
    property bool labelUp: false
    property var pendingLabelInfo: null
    property int pendingCorner: 2
    property int labelDelay: 1000
    property bool infoOpen: false
    property bool clockOpen: true
    property string clockTime: ""
    property string clockDate: ""
    property string glassImage: ""

    FontLoader { id: homeFace; source: "file:///var/lib/tvweb/assets/fonts/Manrope-Regular.ttf" }
    property string clockFamily: homeFace.status === FontLoader.Ready ? homeFace.name : titleFamily

    function updateClock() {
        var d = new Date();
        var h = d.getHours();
        win.clockTime = (h % 12 || 12) + ":" + (d.getMinutes() < 10 ? "0" : "") + d.getMinutes() + (h < 12 ? " AM" : " PM");
        win.clockDate = Qt.formatDate(d, "dddd, MMMM d");
    }
    function toggleInfo() { win.infoOpen = !win.infoOpen; if (win.caption === "brief" && win.labelUp) labelOut.restart(); }
    function toggleClock() { win.clockOpen = !win.clockOpen; }
    Timer { interval: 10000; running: true; repeat: true; onTriggered: win.updateClock() }
    Component.onCompleted: win.updateClock()

    FontLoader { id: lgRegular; source: "file:///usr/share/fonts/LG_Display-Regular.ttf" }
    FontLoader { id: lgLight; source: "file:///usr/share/fonts/LG_Display-Light.ttf" }
    property string titleFamily: lgRegular.status === FontLoader.Ready ? lgRegular.name : ""
    property string textFamily: lgLight.status === FontLoader.Ready ? lgLight.name : titleFamily

    // The TV's menu language, such as sv_SE: LG's screen saver app keeps en_US.
    property string tvLocale: "__TVWEB_LOCALE__"

    // The TV's language, for the message shown with nothing to show.
    function lang() {
        var n = String(win.tvLocale || Qt.locale().name || "en").toLowerCase().replace("_", "-");
        return n === "pt-br" ? n : n.split("-")[0];
    }

    function later(seconds) {
        asker.interval = Math.max(1, seconds) * 1000;
        asker.restart();
    }

    function ask(dir) {
        if (win.asking || a.waiting || b.waiting || win.transitioning) { if (!dir) win.later(1); return; }
        win.asking = true;
        var x = new XMLHttpRequest();
        win.askRequest = x;
        askTimeout.restart();
        x.onreadystatechange = function () {
            if (x.readyState !== XMLHttpRequest.DONE) return;
            win.asking = false;
            win.askRequest = null;
            askTimeout.stop();
            var d = null;
            try { d = JSON.parse(x.responseText); } catch (e) { d = null; }
            if (!d) { win.later(30); return; }
            if (d.seconds) win.seconds = d.seconds;
            if (win.seq < 0 && typeof d.seq === "number") win.seq = d.seq;
            if (d.fit) win.fit = d.fit;
            if (d.caption) win.caption = d.caption;
            if (!d.ok || !d.image) {
                if (!win.started) win.note = d.message || d.error || "";
                // The first painting is on its way, or nothing is picked yet.
                win.later(d.waiting ? 10 : 60);
                return;
            }
            if (d.image === win.shownImage) { win.later(win.seconds); return; }
            var next = win.activeFrame === a ? b : a;
            next.imageKey = d.image;
            next.fit = win.fit;
            // Stepped through by hand: a quicker fade.
            next.fadeMs = dir ? 600 : 1000;
            next.show(win.origin + d.image + (d.image.indexOf("?") < 0 ? "?" : "&") + "variant=home", d.info);
        };
        x.open("GET", win.api + (dir ? (win.api.indexOf("?") === -1 ? "?" : "&") + "dir=" + dir : ""));
        x.setRequestHeader("X-Glasshouse-Lang", win.lang());
        x.send();
    }

    function captionCorner(info) {
        var s = info && info.saverCorner;
        var c = typeof s === "string" && /^[0-3]$/.test(s) ? Number(s) : 2;
        return c === 1 ? 3 : c;
    }

    function shown(f) {
        win.lastShown = Date.now();
        win.activeFrame = f;
        win.shownImage = f.imageKey;
        win.labelSettling = true;
        var other = f === a ? b : a;
        other.fadeMs = f.fadeMs;
        f.z = 2;
        other.z = 1;
        f.opacity = 1;
        other.opacity = 1;
        win.transitioning = true;
        release.target = other;
        release.interval = f.fadeMs + 80;
        release.restart();
        win.started = true;
        win.note = "";
        labelIn.stop();
        labelShow.stop();
        labelOut.stop();
        win.labelUp = false;
        win.pendingLabelInfo = f.info;
        win.pendingCorner = win.captionCorner(f.info);
        win.labelDelay = f.fadeMs;
        labelCommit.restart();
        win.later(win.seconds);
    }

    // Next or Previous pressed on the dashboard: a new seq.
    function poll() {
        if (win.polling || win.asking) return;
        win.polling = true;
        var x = new XMLHttpRequest();
        win.pollRequest = x;
        pollTimeout.restart();
        x.onreadystatechange = function () {
            if (x.readyState !== XMLHttpRequest.DONE) return;
            win.polling = false;
            win.pollRequest = null;
            pollTimeout.stop();
            var d = null;
            try { d = JSON.parse(x.responseText); } catch (e) { d = null; }
            if (!d || typeof d.seq !== "number" || win.asking || a.waiting || b.waiting || win.transitioning) return;
            if (win.seq < 0) { win.seq = d.seq; return; }
            if (d.seq === win.seq) return;
            win.seq = d.seq;
            asker.stop();
            win.ask(d.dir === "prev" ? "prev" : "next");
        };
        x.open("GET", win.commandUrl);
        x.send();
    }

    Timer { id: askTimeout; interval: 15000; onTriggered: { var x = win.askRequest; win.askRequest = null; win.asking = false; if (x) x.abort(); win.later(2); } }
    Timer { id: pollTimeout; interval: 10000; onTriggered: { var x = win.pollRequest; win.pollRequest = null; win.polling = false; if (x) x.abort(); } }
    Timer { interval: 5000; running: true; repeat: true; onTriggered: { if (!win.asking && Math.abs(Date.now() - win.lastShown) > (win.seconds + 30) * 1000) { win.lastShown = Date.now(); win.ask(""); } } }
    Timer { id: asker; interval: 500; running: true; repeat: false; onTriggered: win.ask("") }
    Timer { interval: 1500; running: true; repeat: true; onTriggered: win.poll() }
    NumberAnimation { target: win; property: "t"; from: 0; to: 60000; duration: 60000000; loops: Animation.Infinite; running: true }
    // The picture faded out lets go of its memory.
    Timer {
        id: release
        property var target: null
        interval: 3500
        onTriggered: {
            if (target && target !== win.activeFrame && !target.waiting) { target.fadeMs = 0; target.opacity = 0; target.clear(); }
            win.transitioning = false;
        }
    }
    // Fade the old label fully before changing its text, size or corner.
    Timer {
        id: labelCommit
        interval: 550
        onTriggered: {
            win.shownInfo = win.pendingLabelInfo;
            win.labelFrame = win.activeFrame;
            win.glassImage = win.origin + win.shownImage + "&variant=glass";
            win.corner = win.pendingCorner;
            labelIn.interval = Math.max(100, win.labelDelay - 550 + 120);
            labelIn.restart();
        }
    }
    Timer {
        id: labelIn
        interval: 570
        onTriggered: {
            labelShow.restart();
        }
    }
    Timer {
        id: labelShow
        interval: 80
        onTriggered: {
            win.labelSettling = false;
            win.labelUp = !!win.shownInfo && win.caption !== "off";
            if (win.caption === "brief") labelOut.restart();

        }
    }
    Timer { id: labelOut; interval: 20000; onTriggered: win.labelUp = false }

    // 0 is drawn at about two thirds of 1.
    Item {
        anchors.fill: parent
        opacity: 1

        Frame { id: a; t: win.t; onReady: win.shown(a); onFailed: win.later(20) }
        Frame { id: b; t: win.t; onReady: win.shown(b); onFailed: win.later(20) }

        // A museum's label: title, artist and date, and where it is from.
        Rectangle {
            id: label
            z: 3
            property int margin: 54
            width: win.infoOpen ? Math.max(words.width + 44, 160) : 56
            height: win.infoOpen ? words.height + 82 : 56
            radius: 14
            color: "transparent"
            opacity: win.labelUp ? 1 : 0
            visible: opacity > 0
            Behavior on opacity { NumberAnimation { duration: 500 } }
            x: Math.round(((win.corner % 2) ? win.width - width - margin : margin) + 8 * Math.sin(win.t / 67))
            y: Math.round((win.corner >= 2 ? win.height - height - margin : margin) + 8 * Math.sin(win.t / 79))
            clip: true
            border.width: 1
            border.color: "#30ffffff"

            Image { x: -label.x; y: -label.y; width: win.width; height: win.height; source: win.glassImage; fillMode: Image.Stretch; opacity: 0.12; asynchronous: true; cache: true }
            Rectangle { anchors.fill: parent; radius: 14; color: "#10ffffff" }
            Item {
                id: infoSymbol
                width: 56; height: 56; x: label.width - width
                Rectangle { width: 26; height: 26; radius: 13; anchors.centerIn: parent; color: "transparent"; border.color: "#e6ffffff"; border.width: 2 }
                Text { anchors.centerIn: parent; text: "i"; color: "white"; font.family: win.clockFamily; font.pixelSize: 22 }
            }
            MouseArea { anchors.fill: parent; onClicked: { win.toggleInfo(); mouse.accepted = true; } }
            Rectangle { anchors.fill: parent; radius: 14; color: "#16131a22" }
            Text {
                id: titleMeasure
                visible: false
                text: win.shownInfo && win.shownInfo.title ? win.shownInfo.title : ""
                font.family: win.titleFamily
                font.pixelSize: 30
                font.italic: false
            }
            Text {
                id: creditMeasure
                visible: false
                text: win.shownInfo && win.shownInfo.credit ? win.shownInfo.credit : ""
                font.family: win.textFamily
                font.pixelSize: 19
            }
            Column {
                id: words
                x: 22
                y: 62
                spacing: 6
                visible: win.infoOpen
                Text {
                    text: win.shownInfo && win.shownInfo.title ? win.shownInfo.title : ""
                    visible: text !== ""
                    // A wrapped Text's own measure follows its width, so an
                    // unwrapped copy says how wide the title wants to be.
                    width: Math.min(titleMeasure.implicitWidth + 1, 760)
                    wrapMode: Text.WordWrap
                    color: "#ffffff"
                    font.family: win.titleFamily
                    font.pixelSize: 30
                    font.italic: false
                }
                Text {
                    text: win.shownInfo ? [win.shownInfo.artist, win.shownInfo.date].filter(function (s) { return !!s; }).join(", ") : ""
                    visible: text !== ""
                    width: Math.min(implicitWidth, 760)
                    elide: Text.ElideRight
                    color: "#ffffff"
                    font.family: win.textFamily
                    font.pixelSize: 24
                }
                Text {
                    text: win.shownInfo && win.shownInfo.description ? win.shownInfo.description : ""
                    visible: text !== ""
                    width: 680
                    wrapMode: Text.WordWrap
                    color: "#ffffff"
                    font.family: win.textFamily
                    font.pixelSize: 23
                    lineHeight: 1.25
                }
                Text {
                    text: win.shownInfo && win.shownInfo.credit ? win.shownInfo.credit : ""
                    visible: text !== ""
                    // A museum's credit line is shown whole, so it wraps.
                    width: Math.min(creditMeasure.implicitWidth + 1, 760)
                    wrapMode: Text.WordWrap
                    color: "#ffffff"
                    font.family: win.textFamily
                    font.pixelSize: 19
                }
            }
        }

        Rectangle {
            id: artClock
            z: 4
            x: win.width - width - 77 + Math.round(12 * Math.sin(win.t / 61))
            y: 41 + Math.round(12 * Math.sin(win.t / 73))
            width: win.clockOpen ? Math.max(clockWords.width + 48, 300) : 56
            height: win.clockOpen ? clockWords.height + 28 : 56
            radius: win.clockOpen ? 18 : 14
            color: "#16131a22"
            clip: true
            border.width: 1
            border.color: "#30ffffff"
            Image { x: -artClock.x; y: -artClock.y; width: win.width; height: win.height; source: win.glassImage; fillMode: Image.Stretch; opacity: 0.12; asynchronous: true; cache: true }
            Rectangle { anchors.fill: parent; radius: artClock.radius; color: "#10ffffff" }
            Column {
                id: clockWords
                x: 24; y: 14; spacing: 8
                visible: win.clockOpen
                Text { text: win.clockTime; color: "white"; font.family: win.clockFamily; font.pixelSize: 64; font.letterSpacing: -2 }
                Text { text: win.clockDate; color: "white"; font.family: win.clockFamily; font.pixelSize: 21 }
            }
            Item {
                visible: !win.clockOpen
                width: 56; height: 56; x: artClock.width - width
                Rectangle { width: 26; height: 26; radius: 13; anchors.centerIn: parent; color: "transparent"; border.color: "#e6ffffff"; border.width: 2 }
                Rectangle { width: 2; height: 8; x: 27; y: 20; radius: 1; color: "white" }
                Rectangle { width: 8; height: 2; x: 27; y: 27; radius: 1; color: "white" }
            }
            MouseArea { anchors.fill: parent; onClicked: { win.toggleClock(); mouse.accepted = true; } }
        }

        /*
         * A picture whose licence asks for its credit (ESA's, a photographer's
         * on Commons) keeps it on screen, small, while the label is not up,
         * in the bottom corner on the other side from the label.
         */
        Rectangle {
            id: creditBox
            z: 3
            property bool needed: !!(win.shownInfo && win.shownInfo.mustCredit) && win.started
            property string line: win.shownInfo ? [win.shownInfo.artist, win.shownInfo.credit].filter(function (s) { return !!s; }).join(" \u00b7 ") : ""
            width: creditText.width + 20
            height: creditText.height + 12
            radius: 3
            color: "#000000"
            opacity: needed && !(win.labelUp && win.infoOpen) ? 0.7 : 0
            visible: opacity > 0
            Behavior on opacity { NumberAnimation { duration: 500 } }
            x: (win.corner % 2) ? 40 : win.width - width - 40
            y: win.height - height - 36
            Text {
                id: creditMeasureSmall
                visible: false
                text: creditBox.line
                font.family: win.textFamily
                font.pixelSize: 17
            }
            Text {
                id: creditText
                x: 10
                y: 6
                text: creditBox.line
                width: Math.min(creditMeasureSmall.implicitWidth + 1, 900)
                wrapMode: Text.WordWrap
                color: "#ffffff"
                font.family: win.textFamily
                font.pixelSize: 17
            }
        }

        Rectangle { anchors.fill: parent; z: 10; color: "black"; opacity: win.level ? 0 : 0.32 }

        // With nothing to show: where to add some, drifting like the pictures.
        Text {
            visible: !win.started && win.note !== ""
            text: win.note
            width: 900
            wrapMode: Text.WordWrap
            horizontalAlignment: Text.AlignHCenter
            color: "#ffffff"
            font.family: win.textFamily
            font.pixelSize: 30
            x: (win.width - width) / 2 + 300 * Math.sin(win.t / 47)
            y: (win.height - height) / 2 + 300 * Math.sin(win.t / 61 + 1)
        }
    }
}
