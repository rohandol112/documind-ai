"use client";

import { useEffect, useState } from "react";
import { getProviders, signIn } from "next-auth/react";
import { Button } from "@/components/ui/button";

export default function OAuthProviders() {
  const [providers, setProviders] = useState<any>(null);

  useEffect(() => {
    getProviders().then(setProviders);
  }, []);

  if (!providers) return null;

  return (
    <div className="flex flex-col gap-2 mt-4">
      {Object.values(providers).map((provider: any) => (
        provider.id !== "credentials" && (
          <Button
            key={provider.name}
            className="w-full glass-button-solid"
            onClick={() => signIn(provider.id)}
          >
            Sign in with {provider.name}
          </Button>
        )
      ))}
    </div>
  );
}
