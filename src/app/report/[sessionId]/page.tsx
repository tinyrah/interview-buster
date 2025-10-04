export default function ReportPage({ params }: { params: { sessionId: string } }) {
  return (
    <main>
      <h1>Report: {params.sessionId}</h1>
    </main>
  );
}
