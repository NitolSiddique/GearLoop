export const GEAR_FALLBACK_IMAGE =
  "data:image/svg+xml;utf8," +
  encodeURIComponent(
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 500" role="img" aria-label="Outdoor gear placeholder">
      <rect width="800" height="500" fill="#F8FAF9" />
      <rect x="24" y="24" width="752" height="452" rx="24" fill="#E5EBE8" />
      <path d="M180 370 L345 165 L455 295 L525 220 L640 370 Z" fill="#14532D" opacity="0.2" />
      <path d="M275 370 L400 205 L525 370 Z" fill="#14532D" opacity="0.35" />
      <circle cx="565" cy="145" r="34" fill="#D97706" opacity="0.45" />
    </svg>`
  );

// Ordered from most specific multi-word phrases to generic single-word keywords.
const ITEM_KEYWORD_IMAGES: Array<{ keywords: string[]; url: string }> = [
  // Water safety must match before generic "jacket"
  {
    keywords: ["life jacket", "life vest", "flotation", "pfd"],
    url: "https://images.unsplash.com/photo-1779866732550-0c7a5722f988?auto=format&fit=crop&w=800&q=80",
  },
  // Specific tent types must match before generic "backpack" or "tent"
  {
    keywords: ["backpacking tent", "ultralight tent", "2-person"],
    url: "https://images.unsplash.com/photo-1478131143081-80f7f84ca84d?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["dome tent", "4-person"],
    url: "https://images.unsplash.com/photo-1504280390367-361c6d9f38f4?auto=format&fit=crop&w=800&q=80",
  },
  // Specific bike types
  {
    keywords: ["mountain bike", "mtb", "trail bike"],
    url: "https://images.unsplash.com/photo-1541625602330-2277a4c46182?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["city bike", "commuter bike", "road bike", "urban bike"],
    url: "https://images.unsplash.com/photo-1663788910909-a62aa04b1ed7?auto=format&fit=crop&w=800&q=80",
  },
  // Specific camping & hiking gear
  {
    keywords: ["sleeping bag", "sleeping pad", "mattress", "quilt"],
    url: "https://images.unsplash.com/photo-1749069557239-62fd97bf379e?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["camp stove", "camping stove", "burner", "cookware", "kettle"],
    url: "https://images.unsplash.com/photo-1768146336075-c081a5702c50?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["trekking poles", "hiking poles", "poles"],
    url: "https://images.unsplash.com/photo-1551632811-561732d1e306?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["hiking backpack", "backpack", "rucksack", "daypack"],
    url: "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?auto=format&fit=crop&w=800&q=80",
  },
  // Team sports
  {
    keywords: ["cricket kit", "cricket"],
    url: "https://images.unsplash.com/photo-1630739297562-edb7ba5379af?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["football kit", "football", "soccer"],
    url: "https://images.unsplash.com/photo-1517927033932-b3d18e61fb3a?auto=format&fit=crop&w=800&q=80",
  },
  // Water sports
  {
    keywords: ["single kayak", "kayak", "canoe", "paddle", "raft", "sup", "oar"],
    url: "https://images.unsplash.com/photo-1596837012903-e10114613a8e?auto=format&fit=crop&w=800&q=80",
  },
  // Generic fallback item keywords
  {
    keywords: ["tent", "shelter", "bivy", "tarp"],
    url: "https://images.unsplash.com/photo-1504280390367-361c6d9f38f4?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["bike", "bicycle"],
    url: "https://images.unsplash.com/photo-1541625602330-2277a4c46182?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["belay", "harness", "rope", "climbing", "carabiner", "helmet"],
    url: "https://images.unsplash.com/photo-1522163182402-834f871fd851?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["lantern", "headlamp", "flashlight", "lamp"],
    url: "https://images.unsplash.com/photo-1517824806704-9040b037703b?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["hammock", "camp chair", "chair"],
    url: "https://images.unsplash.com/photo-1520095972714-909e91b0cee3?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["cooler", "ice chest", "thermos"],
    url: "https://images.unsplash.com/photo-1523987355523-c7b5b0dd90a7?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["jacket", "shell", "parka", "fleece", "rainwear"],
    url: "https://images.unsplash.com/photo-1591047139829-d91aecb6caea?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["boots", "boot", "footwear", "shoe"],
    url: "https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=800&q=80",
  },
];

// Distinct fallback photo per category so no two unrelated categories share an image.
const CATEGORY_FALLBACK_IMAGES: Array<{ keywords: string[]; url: string }> = [
  {
    keywords: ["water sports", "water"],
    url: "https://images.unsplash.com/photo-1596837012903-e10114613a8e?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["cycling", "bike"],
    url: "https://images.unsplash.com/photo-1541625602330-2277a4c46182?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["camping", "camp"],
    url: "https://images.unsplash.com/photo-1504280390367-361c6d9f38f4?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["hiking", "trekking"],
    url: "https://images.unsplash.com/photo-1551632811-561732d1e306?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["team sports", "sports"],
    url: "https://images.unsplash.com/photo-1517927033932-b3d18e61fb3a?auto=format&fit=crop&w=800&q=80",
  },
];

const DEFAULT_OUTDOOR_IMAGE =
  "https://images.unsplash.com/photo-1501555088652-021faa106b9b?auto=format&fit=crop&w=800&q=80";

export function getGearImage(item: {
  name: string;
  category?: string | null;
  image_url?: string | null;
}): string {
  const custom = item.image_url?.trim();
  if (custom) {
    return custom;
  }

  const name = item.name.toLowerCase();
  for (const entry of ITEM_KEYWORD_IMAGES) {
    if (entry.keywords.some((kw) => name.includes(kw))) {
      return entry.url;
    }
  }

  const category = (item.category ?? "").toLowerCase();
  for (const entry of CATEGORY_FALLBACK_IMAGES) {
    if (entry.keywords.some((kw) => category.includes(kw))) {
      return entry.url;
    }
  }

  return DEFAULT_OUTDOOR_IMAGE;
}
