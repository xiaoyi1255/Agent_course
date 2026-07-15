import { Outlet } from 'react-router-dom'
import NavBar from './NavBar.jsx'
import './layout.css'

export default function Layout() {
  return (
    <div className="shell">
      <NavBar />
      <main className="shell-main">
        <Outlet />
      </main>
    </div>
  )
}
