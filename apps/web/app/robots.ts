import { MetadataRoute } from "next";

export default function robots(): MetadataRoute.Robots {
  return {
    rules: [
      {
        userAgent: "*",
        allow: ["/", "/browse", "/products/"],
        disallow: ["/admin", "/cart", "/checkout", "/messages", "/profile", "/orders"],
      },
    ],
    sitemap: "http://localhost:3000/sitemap.xml",
  };
}

