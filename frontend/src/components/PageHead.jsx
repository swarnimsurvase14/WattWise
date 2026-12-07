export default function PageHead({ title, sub, badge }) {
  return (
    <>
      <h1>{title}{badge && <span className="badge">{badge}</span>}</h1>
      <p className="sub">{sub}</p>
    </>
  );
}
