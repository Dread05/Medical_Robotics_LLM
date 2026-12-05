
export const dynamic = "force-dynamic";

export async function POST(request: Request) {
  const backendUrl = process.env.MEDROB_API_URL;
  const apiKey = process.env.MEDROB_API_KEY;

  if (!backendUrl || !apiKey) {
    return Response.json(
      { detail: "Backend configuration is missing." },
      { status: 500 }
    );
  }

  try {
    const body = await request.json();

    const response = await fetch(
      `${backendUrl.replace(/\/$/, "")}/chat`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-API-Key": apiKey,
          "ngrok-skip-browser-warning": "true",
        },
        body: JSON.stringify(body),
        cache: "no-store",
      }
    );

    const data = await response.json();

    return Response.json(data, { status: response.status });
  } catch {
    return Response.json(
      { detail: "Unable to connect to the AI backend." },
      { status: 502 }
    );
  }
}
