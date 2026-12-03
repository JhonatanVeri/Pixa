// Foto del usuario, o sus iniciales si aun no ha cargado una.
export default function Avatar({ profile, size = 40 }) {
  const initials = (profile.name || 'U').trim().split(/\s+/).slice(0, 2).map((w) => w[0]).join('').toUpperCase()
  return profile.photo
    ? <img className="avatar" src={profile.photo} alt="" width={size} height={size} />
    : <span className="avatar ph" style={{ width: size, height: size, fontSize: size * 0.4 }} aria-hidden="true">{initials}</span>
}
