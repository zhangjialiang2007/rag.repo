import { BrowserRouter, NavLink, Route, Routes } from 'react-router-dom'
import EmbedPage from './pages/EmbedPage'
import RetrievePage from './pages/RetrievePage'
import ChunkPage from './pages/ChunkPage'
import StorePage from './pages/StorePage'
import './styles.css'

export default function App() {
  return (
    <BrowserRouter>
      <div className="app-shell">
        <header className="app-header">
          <h1>RAG 工作台</h1>
          <p>切片 · 向量化 · 存储 · 召回</p>
        </header>
        <nav className="app-nav">
          <NavLink to="/" end>文档切片</NavLink>
          <NavLink to="/embed">向量化</NavLink>
          <NavLink to="/store">向量库</NavLink>
          <NavLink to="/retrieve">检索召回</NavLink>
        </nav>
        <main className="app-main">
          <Routes>
            <Route path="/" element={<ChunkPage />} />
            <Route path="/embed" element={<EmbedPage />} />
            <Route path="/store" element={<StorePage />} />
            <Route path="/retrieve" element={<RetrievePage />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  )
}
