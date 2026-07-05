from flask import Flask, jsonify, request, session, render_template
from flask_cors import CORS
import uuid
from datetime import datetime

app = Flask(__name__)
app.secret_key = "techstore-secret-key-change-in-prod"
CORS(app, supports_credentials=True)

# ── In-memory data store ──────────────────────────────────────────────────────

PRODUCTS = [
    # ── Laptops ──────────────────────────────────────────────────────────────
    {"id": "p1", "name": "NovaPro X1 Laptop", "brand": "NovaTech", "category": "Laptops",
     "price": 1299.99, "original_price": 1499.99, "stock": 12,
     "rating": 4.7, "reviews": 384, "image": "https://images.unsplash.com/photo-1525547719571-a2d4ac8945e2?w=400&h=300&fit=crop&auto=format&q=80",
     "specs": ["Intel Core i7-13th Gen", "16GB DDR5 RAM", "512GB NVMe SSD", "15.6\" 2K IPS Display"],
     "description": "A powerhouse laptop built for creators and developers. Thin, fast, and ready for anything."},
    {"id": "p9", "name": "SlimBook Air 14", "brand": "NovaTech", "category": "Laptops",
     "price": 849.99, "original_price": 999.99, "stock": 18,
     "rating": 4.4, "reviews": 521, "image": "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=400&h=300&fit=crop&auto=format&q=80",
     "specs": ["Intel Core i5-13th Gen", "8GB LPDDR5", "256GB SSD", "14\" FHD IPS, 400 nits"],
     "description": "Feather-light at 1.1 kg, yet powerful enough for a full workday. 18-hour battery life."},
    {"id": "p10", "name": "ProBook Creator 16", "brand": "PixelArm", "category": "Laptops",
     "price": 1899.99, "original_price": None, "stock": 6,
     "rating": 4.9, "reviews": 112, "image": "https://images.unsplash.com/photo-1611532736597-de2d4265fba3?w=400&h=300&fit=crop&auto=format&q=80",
     "specs": ["Apple M3 Pro chip", "18GB Unified Memory", "512GB SSD", "16.2\" Liquid Retina XDR"],
     "description": "Built for professionals who render, compose, and compile all day without a power brick nearby."},
    {"id": "p11", "name": "GamerLite G15", "brand": "VoltGaming", "category": "Laptops",
     "price": 1099.99, "original_price": 1199.99, "stock": 9,
     "rating": 4.5, "reviews": 743, "image": "https://images.unsplash.com/photo-1603302576837-37561b2e2302?w=400&h=300&fit=crop&auto=format&q=80",
     "specs": ["AMD Ryzen 9 7945HX", "NVIDIA RTX 4060", "16GB DDR5", "15.6\" 165Hz FHD"],
     "description": "Mid-range gaming muscle that won't cook your lap. Quiet fans, blazing frames."},

    # ── Audio ─────────────────────────────────────────────────────────────────
    {"id": "p2", "name": "SoundWave Pro Headphones", "brand": "AudioSphere", "category": "Audio",
     "price": 249.99, "original_price": 299.99, "stock": 45,
     "rating": 4.5, "reviews": 1203, "image": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&h=300&fit=crop&auto=format&q=80",
     "specs": ["Active Noise Cancellation", "40hr Battery", "Hi-Res Audio", "USB-C & 3.5mm"],
     "description": "Studio-grade sound with industry-leading noise cancellation. Your music, undisturbed."},
    {"id": "p12", "name": "BassDrops True Wireless", "brand": "AudioSphere", "category": "Audio",
     "price": 89.99, "original_price": 119.99, "stock": 80,
     "rating": 4.3, "reviews": 3204, "image": "https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=400&h=300&fit=crop&auto=format&q=80",
     "specs": ["10mm Dynamic Driver", "ANC + Transparency", "32hr Total Battery", "IPX5 Waterproof"],
     "description": "Big sound in a tiny package. Built for commutes, runs, and everything in between."},
    {"id": "p13", "name": "StudioBar Soundbar", "brand": "SonicEdge", "category": "Audio",
     "price": 329.99, "original_price": 399.99, "stock": 22,
     "rating": 4.6, "reviews": 389, "image": "https://images.unsplash.com/photo-1545454675-3531b543be5d?w=400&h=300&fit=crop&auto=format&q=80",
     "specs": ["3.1 Channel", "Dolby Atmos", "HDMI eARC", "Bluetooth 5.3"],
     "description": "Cinema-quality audio for your living room. One cable, immersive surround sound."},
    {"id": "p14", "name": "PocketCast Portable Speaker", "brand": "SonicEdge", "category": "Audio",
     "price": 59.99, "original_price": None, "stock": 150,
     "rating": 4.2, "reviews": 5812, "image": "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=400&h=300&fit=crop&auto=format&q=80",
     "specs": ["360° Sound", "IPX7 Waterproof", "12hr Battery", "USB-C Charging"],
     "description": "Take the party anywhere. Floats in water, survives drops, and still sounds great."},

    # ── Monitors ─────────────────────────────────────────────────────────────
    {"id": "p3", "name": "PixelView 4K Monitor", "brand": "DisplayMax", "category": "Monitors",
     "price": 549.99, "original_price": 649.99, "stock": 8,
     "rating": 4.8, "reviews": 217, "image": "https://images.unsplash.com/photo-1527443224154-c4a3942d3acf?w=400&h=300&fit=crop&auto=format&q=80",
     "specs": ["4K UHD 3840×2160", "144Hz Refresh Rate", "1ms Response Time", "HDR600"],
     "description": "Immersive 4K clarity meets smooth 144Hz gaming. The last monitor you'll ever need."},
    {"id": "p15", "name": "UltraWide Curve 34\"", "brand": "DisplayMax", "category": "Monitors",
     "price": 699.99, "original_price": 799.99, "stock": 5,
     "rating": 4.7, "reviews": 183, "image": "https://images.unsplash.com/photo-1616763355548-1b606f439f86?w=400&h=300&fit=crop&auto=format&q=80",
     "specs": ["3440×1440 UWQHD", "100Hz", "1800R Curve", "KVM Switch Built-in"],
     "description": "Wrap your workflow around you. Replaces two monitors, doubles your focus."},
    {"id": "p16", "name": "PortaScreen 15.6\"", "brand": "PixelArm", "category": "Monitors",
     "price": 219.99, "original_price": 249.99, "stock": 35,
     "rating": 4.3, "reviews": 641, "image": "https://images.unsplash.com/photo-1593642632559-0c6d3fc62b89?w=400&h=300&fit=crop&auto=format&q=80",
     "specs": ["1080p IPS", "USB-C One-Cable", "Built-in Kickstand", "450 nits"],
     "description": "Your second screen, anywhere. Plug into your laptop and double your workspace in seconds."},

    # ── Peripherals ──────────────────────────────────────────────────────────
    {"id": "p4", "name": "SwiftKey Mechanical Keyboard", "brand": "KeyForge", "category": "Peripherals",
     "price": 129.99, "original_price": None, "stock": 30,
     "rating": 4.6, "reviews": 892, "image": "https://images.unsplash.com/photo-1595044426077-d36d9236d54a?w=400&h=300&fit=crop&auto=format&q=80",
     "specs": ["Cherry MX Red Switches", "RGB Backlight", "Aluminum Frame", "N-Key Rollover"],
     "description": "The satisfying click of mechanical switches meets sleek minimalist design."},
    {"id": "p6", "name": "VortexCam Webcam 4K", "brand": "StreamTech", "category": "Peripherals",
     "price": 189.99, "original_price": 219.99, "stock": 55,
     "rating": 4.3, "reviews": 478, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTElbsKcpVcFxCGOjblEZ9D1SiJw0rC4tntT7OMFzwP8A&s=10",
     "specs": ["4K 30fps / 1080p 60fps", "Sony Sensor", "Auto-Focus", "Built-in Noise Cancelling Mic"],
     "description": "Look your best on every call. Professional streaming quality, plug-and-play simple."},
    {"id": "p7", "name": "NimbleMouse Pro", "brand": "KeyForge", "category": "Peripherals",
     "price": 79.99, "original_price": None, "stock": 100,
     "rating": 4.5, "reviews": 2104, "image": "https://images.unsplash.com/photo-1527814050087-3793815479db?w=400&h=300&fit=crop&auto=format&q=80",
     "specs": ["25,600 DPI", "8 Programmable Buttons", "70hr Battery", "2.4GHz Wireless"],
     "description": "Precision engineered for gamers and power users alike. Zero-lag wireless freedom."},
    {"id": "p17", "name": "ThinPad Wireless Trackpad", "brand": "KeyForge", "category": "Peripherals",
     "price": 49.99, "original_price": 59.99, "stock": 75,
     "rating": 4.1, "reviews": 934, "image": "https://m.media-amazon.com/images/I/81HrF2qOR8L.jpg",
     "specs": ["Multi-Touch Gestures", "Bluetooth 5.0", "6-Month Battery", "Windows & Mac"],
     "description": "Silky-smooth gestures wherever you work. No dongle, no hassle."},
    {"id": "p18", "name": "StreamDeck Mini", "brand": "StreamTech", "category": "Peripherals",
     "price": 74.99, "original_price": 89.99, "stock": 42,
     "rating": 4.7, "reviews": 1567, "image": "https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=400&h=300&fit=crop&auto=format&q=80",
     "specs": ["6 LCD Keys", "USB-C", "Fully Customizable", "Works with 100+ Apps"],
     "description": "One tap to start a scene, mute your mic, or launch anything. Streamers love it, power users need it."},

    # ── Tablets ──────────────────────────────────────────────────────────────
    {"id": "p5", "name": "ZenPad Ultra Tablet", "brand": "NovaTech", "category": "Tablets",
     "price": 799.99, "original_price": 899.99, "stock": 20,
     "rating": 4.4, "reviews": 156, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSWbKOgKN7GnJQ6LpYDuvOn-4zvcooaKlDYlW50uqz2_w&s=10",
     "specs": ["12.9\" OLED Display", "Snapdragon 8 Gen 2", "256GB Storage", "12hr Battery"],
     "description": "Work, draw, and create on a canvas that feels truly alive. Pen included."},
    {"id": "p19", "name": "KidTab 8\" Learn Edition", "brand": "NovaTech", "category": "Tablets",
     "price": 149.99, "original_price": 179.99, "stock": 60,
     "rating": 4.2, "reviews": 2341, "image": "https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=400&h=300&fit=crop&auto=format&q=80",
     "specs": ["8\" IPS Display", "Drop-Proof Case Included", "Parental Controls", "10hr Battery"],
     "description": "Built tough for tiny hands. Educational apps, parental controls, and a two-year warranty."},
    {"id": "p20", "name": "DrawPad Pro 11\"", "brand": "PixelArm", "category": "Tablets",
     "price": 649.99, "original_price": 699.99, "stock": 14,
     "rating": 4.6, "reviews": 287, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQrnBqdO6L4nTQwmHcEHW8xh5yKpRLDj_fm9XGLTVztig&s=10",
     "specs": ["11\" 120Hz ProMotion", "Apple Pencil 2 Compatible", "M2 Chip", "Thunderbolt Port"],
     "description": "The illustrator's weapon of choice. Zero-lag stylus response that finally feels like paper."},

    # ── Desktops ─────────────────────────────────────────────────────────────
    {"id": "p8", "name": "CoreStation Mini PC", "brand": "CompactCore", "category": "Desktops",
     "price": 649.99, "original_price": 749.99, "stock": 15,
     "rating": 4.6, "reviews": 93, "image": "https://images.unsplash.com/photo-1587202372775-e229f172b9d7?w=400&h=300&fit=crop&auto=format&q=80",
     "specs": ["AMD Ryzen 7 7700", "32GB DDR5", "1TB NVMe SSD", "Wi-Fi 6E"],
     "description": "Desktop power in a palm-sized package. Silent, capable, surprisingly affordable."},
    {"id": "p21", "name": "TowerX Pro Workstation", "brand": "CompactCore", "category": "Desktops",
     "price": 2199.99, "original_price": 2499.99, "stock": 4,
     "rating": 4.8, "reviews": 61, "image": "https://images.unsplash.com/photo-1593640495253-23196b27a87f?w=400&h=300&fit=crop&auto=format&q=80",
     "specs": ["Intel Core i9-14900K", "NVIDIA RTX 4080", "64GB DDR5", "4TB NVMe RAID"],
     "description": "When your projects are too big for a laptop. Renders, compiles, and renders some more."},
    {"id": "p22", "name": "HomeHub NAS Server", "brand": "DataVault", "category": "Desktops",
     "price": 279.99, "original_price": None, "stock": 28,
     "rating": 4.4, "reviews": 318, "image": "https://images.unsplash.com/photo-1558494949-ef010cbdcc31?w=400&h=300&fit=crop&auto=format&q=80",
     "specs": ["4-Bay RAID", "10GbE Port", "Plex & Docker Ready", "ARM Cortex-A57"],
     "description": "Your personal cloud at home. Stream, backup, and share without a monthly subscription."},

    # ── Smart Home ───────────────────────────────────────────────────────────
    {"id": "p23", "name": "LumiHub Smart Hub", "brand": "Lumitech", "category": "Smart Home",
     "price": 69.99, "original_price": 89.99, "stock": 90,
     "rating": 4.3, "reviews": 1874, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQMPv0HHW-bWrd1I7TwPxiatkashjZbNj7DYtgmD_JIvQ&s=10",
     "specs": ["Matter & Thread", "Zigbee 3.0", "Z-Wave Plus", "Works with Alexa, Google, HomeKit"],
     "description": "Connect everything. One hub to rule your lights, locks, sensors, and switches."},
    {"id": "p24", "name": "GuardCam Outdoor Pro", "brand": "SafeView", "category": "Smart Home",
     "price": 119.99, "original_price": 149.99, "stock": 37,
     "rating": 4.5, "reviews": 2209, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQisxCEfkIoSd2VWlWn03eNJC4iKYct0eOyGKsTgT1z-g&s",
     "specs": ["2K HDR Video", "Color Night Vision", "AI Person Detection", "IP67 Weatherproof"],
     "description": "Know what's happening outside before you open the door. No subscription required."},
    {"id": "p25", "name": "LumiStrip Pro RGB", "brand": "Lumitech", "category": "Smart Home",
     "price": 39.99, "original_price": 49.99, "stock": 200,
     "rating": 4.4, "reviews": 6741, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQAooG39HgDllpN8F0xoY_ABFrg-w_3Uy0WrY9z0vh60Q&s=10",
     "specs": ["5m Length", "16M Colors", "Music Sync", "App + Voice Control"],
     "description": "Backlight your setup, accent your shelves, or just set the mood. Works with Alexa and Google."},
    {"id": "p26", "name": "ThermoSmart WiFi Thermostat", "brand": "Lumitech", "category": "Smart Home",
     "price": 149.99, "original_price": 179.99, "stock": 44,
     "rating": 4.6, "reviews": 1032, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRR_dilX4-_-yet3efNupNihinnIgbMSHkSZJWIsw4Ssw&s=10",
     "specs": ["Auto-Schedule Learning", "Energy Usage Reports", "Remote Control", "C-Wire Adapter Included"],
     "description": "Your home learns your schedule. Cuts heating bills by up to 23% in the first year."},

    # ── Smartphones ──────────────────────────────────────────────────────────
    {"id": "p27", "name": "NovaPlus 15 Pro", "brand": "NovaTech", "category": "Smartphones",
     "price": 999.99, "original_price": 1099.99, "stock": 25,
     "rating": 4.7, "reviews": 4821, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRaT1VCg9YNGV9W1TKge_PQTNLIejFazQKAqGBRmkuyCw&s=10",
     "specs": ["6.7\" LTPO OLED 120Hz", "Snapdragon 8 Gen 3", "50MP Triple Camera", "5000mAh / 65W Fast Charge"],
     "description": "Flagship performance, flagship camera, flagship price — minus the unnecessary extras."},
    {"id": "p28", "name": "NovaPlus 15 Lite", "brand": "NovaTech", "category": "Smartphones",
     "price": 499.99, "original_price": 599.99, "stock": 40,
     "rating": 4.4, "reviews": 2193, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcReFhjupp6FHVn5CzNjnbMydCeYOiXHKDJZi5igToIEoQ&s=10",
     "specs": ["6.4\" AMOLED 90Hz", "Snapdragon 7s Gen 2", "64MP + 12MP Dual Camera", "4500mAh / 33W Charge"],
     "description": "All the essentials, none of the compromises. A flagship experience at a mid-range price."},
    {"id": "p29", "name": "RugedPhone X Outdoor", "brand": "IronShell", "category": "Smartphones",
     "price": 549.99, "original_price": None, "stock": 18,
     "rating": 4.3, "reviews": 874, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRBNJAUoULkcTN-OuNun_XZkSoGftjRJS_d4KmS3IKEow&s=10",
     "specs": ["IP68 + MIL-STD-810H", "6000mAh Battery", "Thermal Camera Built-in", "Dual SIM + eSIM"],
     "description": "Built for job sites, hiking trails, and everything your regular phone wouldn't survive."},
    {"id": "p30", "name": "FoldFlip Z6", "brand": "PixelArm", "category": "Smartphones",
     "price": 1299.99, "original_price": 1499.99, "stock": 10,
     "rating": 4.5, "reviews": 562, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQNBjVXnCgQIqzPrw6HRE3Qwe-G6W3aYXjzgdxSnqdOWA&s=10",
     "specs": ["7.6\" Foldable OLED", "Cover Display 3.4\"", "Snapdragon 8 Gen 3", "IPX8 Water Resistant"],
     "description": "Unfold to a tablet, fold to a phone. The future of form factor, refined."},

    # ── Cameras ──────────────────────────────────────────────────────────────
    {"id": "p31", "name": "SnapPro Mirrorless A7", "brand": "LensForge", "category": "Cameras",
     "price": 1499.99, "original_price": 1699.99, "stock": 8,
     "rating": 4.8, "reviews": 341, "image": "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?w=400&h=300&fit=crop&auto=format&q=80",
     "specs": ["24.2MP Full-Frame Sensor", "4K 60fps Video", "5-Axis IBIS", "Dual CFexpress Slots"],
     "description": "Professional stills and cinema-grade video in a body that fits in a jacket pocket."},
    {"id": "p32", "name": "VlogCam DX Mini", "brand": "LensForge", "category": "Cameras",
     "price": 399.99, "original_price": 449.99, "stock": 22,
     "rating": 4.5, "reviews": 1207, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTFGj-_cQ1ilB8GCKw3qiIahu0x-uhd8vL4qbqEqdEKEQ&s=10",
     "specs": ["20MP 1\" Sensor", "4K 30fps", "Flip Touchscreen", "Built-in ND Filters"],
     "description": "Built for creators who move fast. Flip, shoot, upload. Your audience won't wait."},
    {"id": "p33", "name": "ActionX 4 Pro", "brand": "AdventureLens", "category": "Cameras",
     "price": 299.99, "original_price": 349.99, "stock": 50,
     "rating": 4.6, "reviews": 3894, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT7Vl5lXaLXxaFGruahkQpTxIjgmSSxTx37foTUxbjFRQ&s",
     "specs": ["5.3K 60fps", "HorizonSteady Stabilization", "IPX8 Waterproof", "1-Hour Quick Charge"],
     "description": "Strap it to anything. Bike, helmet, drone, surfboard — it just works."},
    {"id": "p34", "name": "InstaDrone Nano", "brand": "SkyVision", "category": "Cameras",
     "price": 799.99, "original_price": 899.99, "stock": 12,
     "rating": 4.4, "reviews": 483, "image": "https://images.unsplash.com/photo-1473968512647-3e447244af8f?w=400&h=300&fit=crop&auto=format&q=80",
     "specs": ["4K 30fps Gimbal Camera", "28-Min Flight Time", "10km Range", "Obstacle Avoidance"],
     "description": "Fits in your palm, shoots like a cinema drone. Return-to-home if signal drops."},

    # ── Networking ───────────────────────────────────────────────────────────
    {"id": "p35", "name": "MeshFlow Pro Trio", "brand": "NetWave", "category": "Networking",
     "price": 299.99, "original_price": 349.99, "stock": 30,
     "rating": 4.7, "reviews": 2103, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRPUehjyOBJFzmx3K5OQSIYalA12xDno7ZTI0UvGMyHXw&s=10",
     "specs": ["Wi-Fi 6E Tri-Band", "Covers 6,000 sq ft", "Self-Healing Mesh", "App-Managed"],
     "description": "Dead zones, eliminated. Three nodes blanket your entire home in fast, stable Wi-Fi."},
    {"id": "p36", "name": "GigaRouter AX6000", "brand": "NetWave", "category": "Networking",
     "price": 189.99, "original_price": 219.99, "stock": 45,
     "rating": 4.5, "reviews": 1456, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTMGEdxXrvedtJyufVTOCSgplACRKtwx0gnI0LGOkuVUA&s=10",
     "specs": ["Wi-Fi 6 AX6000", "8× Gigabit Ports", "VPN Server Built-in", "Advanced QoS"],
     "description": "The router for households that stream 4K, game online, and work from home — all at once."},
    {"id": "p37", "name": "PocketVPN Travel Router", "brand": "NetWave", "category": "Networking",
     "price": 59.99, "original_price": None, "stock": 88,
     "rating": 4.3, "reviews": 921, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRUjyShmlbhRRiBdvVzXqiDrnoR0EQdBTLX3bjNpxRtMg&s=10",
     "specs": ["Wi-Fi 5 AC1200", "OpenVPN / WireGuard", "USB-C Powered", "Works with Hotel / Airport Wi-Fi"],
     "description": "Plug into any ethernet port and create your own private, encrypted Wi-Fi bubble anywhere."},
    {"id": "p38", "name": "NAS LinkSwitch 2.5G", "brand": "DataVault", "category": "Networking",
     "price": 79.99, "original_price": 99.99, "stock": 60,
     "rating": 4.4, "reviews": 538, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQupSscrCReb6Wy7gC2dXCrpYwYE7x-sTvJU43ugG0-eA&s=10",
     "specs": ["8× 2.5GbE Ports", "Fanless Silent Design", "Plug-and-Play", "Rack-Mountable"],
     "description": "Upgrade your home lab or office network to 2.5G without the enterprise price tag."},

    # ── Wearables ────────────────────────────────────────────────────────────
    {"id": "p39", "name": "PulseWatch Ultra 2", "brand": "VitalBand", "category": "Wearables",
     "price": 349.99, "original_price": 399.99, "stock": 33,
     "rating": 4.6, "reviews": 3102, "image": "https://images.unsplash.com/photo-1579586337278-3befd40fd17a?w=400&h=300&fit=crop&auto=format&q=80",
     "specs": ["Always-On AMOLED", "ECG + Blood Oxygen", "GPS + Altimeter", "18-Day Battery"],
     "description": "Your health, tracked precisely. Workouts, sleep, heart rhythm — everything in one band."},
    {"id": "p40", "name": "FitBuddy Lite Band", "brand": "VitalBand", "category": "Wearables",
     "price": 59.99, "original_price": 79.99, "stock": 120,
     "rating": 4.2, "reviews": 7834, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQ7Yc5w8WNXpOarnhtPctrU9RpxzKRcjfI83EDSlty-7A&s=10",
     "specs": ["1.47\" AMOLED", "Step / Calorie / Sleep Tracking", "5ATM Water Resistant", "14-Day Battery"],
     "description": "No frills, no fluff. Just the health data you actually check, all week long."},
    {"id": "p41", "name": "VR Glasses Alpha", "brand": "PixelArm", "category": "Wearables",
     "price": 699.99, "original_price": None, "stock": 7,
     "rating": 4.3, "reviews": 127, "image": "https://images.unsplash.com/photo-1622979135225-d2ba269cf1ac?w=400&h=300&fit=crop&auto=format&q=80",
     "specs": ["MicroLED Waveguide", "6DoF Head Tracking", "4hr Active / 12hr Standby", "Snap Qualifier Chip"],
     "description": "Augmented reality that doesn't look ridiculous. Glasses-form AR for work and navigation."},
    {"id": "p42", "name": "TrackTag Pro Pack (4)", "brand": "FindIt", "category": "Wearables",
     "price": 34.99, "original_price": 44.99, "stock": 300,
     "rating": 4.5, "reviews": 12091, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQNp8oi96keSe8NlvDs4wCeDRil026CcRjpkv8pVYYkiQ&s",
     "specs": ["UWB Precision Finding", "2-Year Battery", "IP67", "Works with iOS & Android"],
     "description": "Stick one on your keys, wallet, bag, and bike. Never spend five minutes looking again."},

    # ── Gaming ───────────────────────────────────────────────────────────────
    {"id": "p43", "name": "VoltConsole X Pro", "brand": "VoltGaming", "category": "Gaming",
     "price": 499.99, "original_price": 549.99, "stock": 15,
     "rating": 4.7, "reviews": 2841, "image": "https://images.unsplash.com/photo-1486572788966-cfd3df1f5b42?w=400&h=300&fit=crop&auto=format&q=80",
     "specs": ["Custom AMD RDNA 4 GPU", "16GB GDDR6", "2TB NVMe SSD", "8K / 4K 120fps Support"],
     "description": "Next-gen gaming with zero compromise. Boots your library in under 3 seconds."},
    {"id": "p44", "name": "HandHeld One Portable", "brand": "VoltGaming", "category": "Gaming",
     "price": 349.99, "original_price": 399.99, "stock": 20,
     "rating": 4.5, "reviews": 1673, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRDTU3TR0xXR-juhTb2Mbd_cpov71hkf9I2nZBMdprPtw&s=10",
     "specs": ["7\" 1080p 120Hz OLED", "Ryzen Z2 Extreme", "1TB SSD", "55Whr Battery"],
     "description": "Your full PC game library in your pocket. Play anywhere, dock at home."},
    {"id": "p45", "name": "HyperPad Pro Controller", "brand": "VoltGaming", "category": "Gaming",
     "price": 89.99, "original_price": None, "stock": 75,
     "rating": 4.6, "reviews": 4520, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQV1oeFwnMjf4LdIs8p_SvoNr-6Xex-3mUxyuuktbes0A&s",
     "specs": ["Hall Effect Joysticks", "4 Back Paddles", "Bluetooth + 2.4GHz + USB-C", "40hr Battery"],
     "description": "Hall effect sticks that never drift. Remappable paddles. Built to outlast any warranty."},
    {"id": "p46", "name": "TactileSeat Racing Rig", "brand": "DriveCore", "category": "Gaming",
     "price": 599.99, "original_price": 699.99, "stock": 6,
     "rating": 4.4, "reviews": 231, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQgWK-17C_C15zn91DA-VUj_IxZyJ6vtP3elehSxiOsbA&s=10",
     "specs": ["Steel Frame", "Adjustable Seat + Pedals", "Fits Wheels up to 340mm", "Universal Mount"],
     "description": "Sim racing without the wobble. A proper cockpit that folds flat when you're done."},

    # ── Charging & Accessories ────────────────────────────────────────────────
    {"id": "p47", "name": "ChargeHub 200W GaN", "brand": "PowerCore", "category": "Accessories",
     "price": 79.99, "original_price": 99.99, "stock": 180,
     "rating": 4.7, "reviews": 5634, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSc3GbN5jcfAro4HUxz_tuFUTNQbM9qQdd5cNl5IC5UTw&s",
     "specs": ["4× USB-C + 2× USB-A", "200W Total Output", "GaN III Technology", "Foldable Prongs"],
     "description": "Charge your laptop, phone, tablet, and earbuds — all from one brick smaller than your palm."},
    {"id": "p48", "name": "SlimBank 26800mAh", "brand": "PowerCore", "category": "Accessories",
     "price": 59.99, "original_price": 74.99, "stock": 95,
     "rating": 4.5, "reviews": 8902, "image": "https://images.unsplash.com/photo-1609091839311-d5365f9ff1c5?w=400&h=300&fit=crop&auto=format&q=80",
     "specs": ["26800mAh Capacity", "140W USB-C PD", "Dual Input Recharge", "Airline Safe"],
     "description": "Six full phone charges in your bag. Recharges a MacBook in under 2 hours."},
    {"id": "p49", "name": "MagDock 3-in-1 Wireless", "brand": "PowerCore", "category": "Accessories",
     "price": 49.99, "original_price": 64.99, "stock": 140,
     "rating": 4.4, "reviews": 3217, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTeliYvvQbpe6cqNmtAjyAWVzRNMXPB5OTGBM6SNc2Wdg&s=10",
     "specs": ["15W MagSafe Phone", "5W Watch Charger", "5W Earbuds Pad", "USB-C 30W Adapter Included"],
     "description": "One spot for everything. Place your devices and walk away. No cables, no chaos."},
    {"id": "p50", "name": "CableKit Pro Braided (6-pack)", "brand": "NovaTech", "category": "Accessories",
     "price": 29.99, "original_price": None, "stock": 500,
     "rating": 4.3, "reviews": 14302, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSJHDKL1CTkFs7cGnCtdC5aWeHw0tgyQAdENQltdS0KQQ&s=10",
     "specs": ["USB-C to USB-C (×2)", "USB-C to Lightning (×2)", "USB-C to Micro-USB (×2)", "240W Rated"],
     "description": "The cables that actually last. Braided nylon, reinforced tips, 30,000-bend tested."},
    {"id": "p51", "name": "ArmMount Pro Dual", "brand": "DeskForge", "category": "Accessories",
     "price": 89.99, "original_price": 109.99, "stock": 55,
     "rating": 4.6, "reviews": 1893, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQuVNz_UPBATftsVMAPr3n6N_ZnMNflM7MzlWfejfIePQ&s=10",
     "specs": ["Holds 2× Monitors up to 32\"", "Full Articulation", "Cable Management", "VESA 75/100mm"],
     "description": "Free your desk from monitor stands. Position two screens exactly where you need them."},
    {"id": "p52", "name": "LapCool Turbo Stand", "brand": "DeskForge", "category": "Accessories",
     "price": 44.99, "original_price": 54.99, "stock": 110,
     "rating": 4.4, "reviews": 2708, "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSNQWs1irmjg5Ho0uuZO02FGvnO5ecIg1ZMZ0B8ybTKGQ&s=10",
     "specs": ["Dual 140mm Fans", "5 Height Settings", "RGB Optional", "USB Hub Built-in (3 Ports)"],
     "description": "Keeps your laptop 12°C cooler. Quieter than your laptop fan at full load."},
]

ORDERS = {}  # order_id -> order dict

# ── Helpers ───────────────────────────────────────────────────────────────────

def get_cart():
    return session.setdefault("cart", {})

def save_cart(cart):
    session["cart"] = cart
    session.modified = True

# ── Product endpoints ─────────────────────────────────────────────────────────

@app.route("/api/products")
def list_products():
    category = request.args.get("category")
    search = request.args.get("q", "").lower()
    sort = request.args.get("sort", "default")

    results = PRODUCTS[:]
    if category and category != "All":
        results = [p for p in results if p["category"] == category]
    if search:
        results = [p for p in results if search in p["name"].lower() or search in p["brand"].lower()]

    if sort == "price_asc":
        results.sort(key=lambda p: p["price"])
    elif sort == "price_desc":
        results.sort(key=lambda p: p["price"], reverse=True)
    elif sort == "rating":
        results.sort(key=lambda p: p["rating"], reverse=True)

    return jsonify(results)

@app.route("/api/products/<product_id>")
def get_product(product_id):
    product = next((p for p in PRODUCTS if p["id"] == product_id), None)
    if not product:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(product)

@app.route("/api/categories")
def list_categories():
    cats = sorted(set(p["category"] for p in PRODUCTS))
    return jsonify(["All"] + cats)

# ── Cart endpoints ────────────────────────────────────────────────────────────

@app.route("/api/cart", methods=["GET"])
def get_cart_route():
    cart = get_cart()
    items = []
    total = 0
    for pid, qty in cart.items():
        product = next((p for p in PRODUCTS if p["id"] == pid), None)
        if product:
            subtotal = product["price"] * qty
            total += subtotal
            items.append({**product, "qty": qty, "subtotal": round(subtotal, 2)})
    return jsonify({"items": items, "total": round(total, 2), "count": sum(cart.values())})

@app.route("/api/cart", methods=["POST"])
def add_to_cart():
    data = request.json or {}
    pid = data.get("product_id")
    qty = int(data.get("qty", 1))
    product = next((p for p in PRODUCTS if p["id"] == pid), None)
    if not product:
        return jsonify({"error": "Product not found"}), 404
    if product["stock"] < qty:
        return jsonify({"error": "Not enough stock"}), 400
    cart = get_cart()
    cart[pid] = cart.get(pid, 0) + qty
    save_cart(cart)
    return jsonify({"message": "Added to cart", "count": sum(cart.values())})

@app.route("/api/cart/<product_id>", methods=["PUT"])
def update_cart(product_id):
    data = request.json or {}
    qty = int(data.get("qty", 0))
    cart = get_cart()
    if qty <= 0:
        cart.pop(product_id, None)
    else:
        cart[product_id] = qty
    save_cart(cart)
    return jsonify({"message": "Cart updated", "count": sum(cart.values())})

@app.route("/api/cart/<product_id>", methods=["DELETE"])
def remove_from_cart(product_id):
    cart = get_cart()
    cart.pop(product_id, None)
    save_cart(cart)
    return jsonify({"message": "Removed from cart", "count": sum(cart.values())})

@app.route("/api/cart", methods=["DELETE"])
def clear_cart():
    session.pop("cart", None)
    return jsonify({"message": "Cart cleared"})

# ── Order endpoints ───────────────────────────────────────────────────────────

@app.route("/api/orders", methods=["POST"])
def place_order():
    data = request.json or {}
    cart = get_cart()
    if not cart:
        return jsonify({"error": "Cart is empty"}), 400

    # Validate required fields
    required = ["name", "email", "address"]
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"Missing field: {field}"}), 400

    items = []
    total = 0
    for pid, qty in cart.items():
        product = next((p for p in PRODUCTS if p["id"] == pid), None)
        if product:
            subtotal = product["price"] * qty
            total += subtotal
            items.append({"product_id": pid, "name": product["name"],
                          "price": product["price"], "qty": qty, "subtotal": round(subtotal, 2)})
            product["stock"] = max(0, product["stock"] - qty)

    order_id = "ORD-" + str(uuid.uuid4())[:8].upper()
    order = {
        "id": order_id,
        "customer": {"name": data["name"], "email": data["email"], "address": data["address"]},
        "items": items,
        "total": round(total, 2),
        "status": "confirmed",
        "placed_at": datetime.utcnow().isoformat() + "Z",
    }
    ORDERS[order_id] = order
    session.pop("cart", None)
    return jsonify(order), 201

@app.route("/api/orders/<order_id>")
def get_order(order_id):
    order = ORDERS.get(order_id)
    if not order:
        return jsonify({"error": "Order not found"}), 404
    return jsonify(order)

# ── Frontend ──────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True, port=5000)
