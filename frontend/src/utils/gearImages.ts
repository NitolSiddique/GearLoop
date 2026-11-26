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

const KEYWORD_IMAGES: Array<{ keywords: string[]; url: string }> = [
  {
    keywords: ["tent", "shelter", "bivy", "tarp"],
    url: "https://images.unsplash.com/photo-1504280390367-361c6d9f38f4?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["backpack", "rucksack", "daypack", "pack"],
    url: "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["sleeping bag", "sleeping", "mattress", "pad", "quilt"],
    url: "https://images.unsplash.com/photo-1510312305653-8ed496efae75?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["stove", "burner", "cookware", "kettle", "cook"],
    url: "https://images.unsplash.com/photo-1523987355523-c7b5b0dd90a7?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["belay", "harness", "rope", "climbing", "carabiner", "helmet"],
    url: "https://images.unsplash.com/photo-1522163182402-834f871fd851?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["kayak", "paddle", "canoe", "raft", "oar", "sup"],
    url: "https://images.unsplash.com/photo-1544551763-46a013bb70d5?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["lantern", "headlamp", "flashlight", "lamp", "light"],
    url: "https://images.unsplash.com/photo-1517824806704-9040b037703b?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["poles", "pole", "trekking"],
    url: "https://images.unsplash.com/photo-1551632811-561732d1e306?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["hammock", "chair"],
    url: "https://images.unsplash.com/photo-1520095972714-909e91b0cee3?auto=format&fit=crop&w=800&q=80",
  },
  {
    keywords: ["cooler", "ice chest", "thermos"],
    url: "https://images.unsplash.com/photo-1478131143081-80f7f84ca84d?auto=format&fit=crop&w=800&q=80",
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

  const haystack = `${item.name} ${item.category ?? ""}`.toLowerCase();
  for (const entry of KEYWORD_IMAGES) {
    if (entry.keywords.some((kw) => haystack.includes(kw))) {
      return entry.url;
    }
  }

  return DEFAULT_OUTDOOR_IMAGE;
}
