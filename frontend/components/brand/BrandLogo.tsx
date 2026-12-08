import { BRAND_NAME } from "./brand";

/** Vanik logo mark on a white rounded tile so it reads on both dark and light headers. */
export default function BrandLogo({ className = "h-10 w-10 rounded-2xl" }: { className?: string }) {
  return (
    <span className={`grid place-items-center bg-white shadow-sm shrink-0 overflow-hidden ${className}`}>
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img src="/vanik-logo.png" alt={`${BRAND_NAME} logo`} className="h-full w-full object-contain p-0.5" />
    </span>
  );
}
