
export const dynamic = "force-dynamic";

export async function GET() {
  const backendUrl = process.env.MEDROB_API_URL;
  const apiKey = process.env.MEDROB_API_KEY;

  if (!backendUrl || !apiKey) {
    return Response.json(
      { detail: "Backend configuration is missing." },
      { status: 500 }
    );
  }

  try {
    const response = await fetch(
      `${backendUrl.replace(/\/$/, "")}/models`,
      {
        headers: {
          "X-API-Key": apiKey,
          "ngrok-skip-browser-warning": "true",
        },
        cache: "no-store",
      }
    );

    const data = await response.json();

    return Response.json(data, { status: response.status });
  } catch {
    return Response.json(
      { detail: "Unable to retrieve models." },
      { status: 502 }
    );
  }
}
