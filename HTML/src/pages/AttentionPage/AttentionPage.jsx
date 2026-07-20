import { useState, useCallback, useMemo } from 'react'
import './AttentionPage.css'

const ROWS = 4
const COLS = 6
const MAX_STEP = 3
const STEP_LABELS = ['初始状态', 'Q、K、V 线性变换', '多头注意力 — 切分', 'Head 1']

function generateMatrix(rows, cols) {
  return Array.from({ length: rows }, () =>
    Array.from({ length: cols }, () => Math.random() * 0.8 - 0.4),
  )
}

function matMul(A, B) {
  const m = A.length
  const n = A[0].length
  const p = B[0].length
  const result = Array.from({ length: m }, () => Array(p).fill(0))
  for (let i = 0; i < m; i++)
    for (let k = 0; k < n; k++)
      for (let j = 0; j < p; j++)
        result[i][j] += A[i][k] * B[k][j]
  return result
}

function formatCell(val) {
  return typeof val === 'number' ? val.toFixed(2) : val
}

function MatrixView({ matrix, className, cols }) {
  return (
    <div className={`atp-matrix ${className || ''}`}>
      {matrix.map((row, ri) => {
        const cells = cols != null ? row.slice(0, cols) : row
        return (
          <div key={ri} className="atp-matrix-row">
            {cells.map((val, ci) => (
              <span key={ci} className="atp-matrix-cell">{formatCell(val)}</span>
            ))}
          </div>
        )
      })}
    </div>
  )
}

export default function AttentionPage() {
  const [step, setStep] = useState(0)

  const embedding = useMemo(() => generateMatrix(ROWS, COLS), [])
  const outputMatrix = useMemo(() => generateMatrix(ROWS, COLS), [])
  const Wq = useMemo(() => generateMatrix(COLS, COLS), [])
  const Wk = useMemo(() => generateMatrix(COLS, COLS), [])
  const Wv = useMemo(() => generateMatrix(COLS, COLS), [])
  const Q = useMemo(() => matMul(embedding, Wq), [embedding, Wq])
  const K = useMemo(() => matMul(embedding, Wk), [embedding, Wk])
  const V = useMemo(() => matMul(embedding, Wv), [embedding, Wv])

  const handleNext = useCallback(() => {
    setStep((s) => Math.min(s + 1, MAX_STEP))
  }, [])

  const handlePrev = useCallback(() => {
    setStep((s) => Math.max(s - 1, 0))
  }, [])

  const handleReset = useCallback(() => {
    setStep(0)
  }, [])

  return (
    <div className="atp">
      <div className="atp-head">
        <div>
          <span className="atp-eyebrow">SELF-ATTENTION · 注意力机制</span>
          <h1>Transformer 前向传播 — 第二阶段：自注意力</h1>
        </div>
        <code className="atp-formula">
          Attention(Q, K, V) = softmax(QK<sup>T</sup> / √d<sub>k</sub>)V
        </code>
      </div>

      <div className="atp-body">
        <div className="atp-viz">
          <div className="atp-flow">

            {/* 嵌入结果矩阵 - 始终显示 */}
            <div className="atp-matrix-block">
              <span className="atp-block-label">嵌入结果 X</span>
              <MatrixView matrix={embedding} />
              <span className="atp-shape">{ROWS} × {COLS}</span>
            </div>

            {/* 箭头 - 始终显示 */}
            <div className="atp-arrow-wrap">
              <span className="atp-arrow-text">→</span>
            </div>

            {/* Step >= 3: Head 1 标签 */}
            {step >= 3 && <span className="atp-head-label">Head 1</span>}

            {/* Step 0: 注意力层 + 结果 */}
            {step === 0 && (
              <>
                <div className="atp-attention-block">
                  <span className="atp-block-label">注意力层</span>
                  <div className="atp-attention-box">
                    <span className="atp-attention-question">?</span>
                  </div>
                </div>

                <div className="atp-arrow-wrap">
                  <span className="atp-arrow-text">→</span>
                </div>

                <div className="atp-matrix-block">
                  <span className="atp-block-label">调整后的值</span>
                  <MatrixView matrix={outputMatrix} className="atp-matrix-output" />
                  <span className="atp-shape">{ROWS} × {COLS}</span>
                </div>
              </>
            )}

            {/* Step >= 1: Q/K/V 线性变换 */}
            {step >= 1 && (
              <div className="atp-qkv-col">
                <div className="atp-qkv-branch">
                  {step < 3 && (
                    <span className={`atp-weight-group${step >= 2 ? ' atp-fade-out' : ''}`}>
                      <span className="atp-op">×</span>
                      <span className="atp-weight-label">W<sub>Q</sub> <span className="atp-weight-shape">(6×6)</span></span>
                      <span className="atp-op">=</span>
                    </span>
                  )}
                  <div className="atp-matrix-block">
                    <span className="atp-block-label atp-label-q atp-label-left">Q: Query，我怎么去找别人？</span>
                    <div className="atp-matrix-container">
                      <MatrixView matrix={Q} className="atp-matrix-q" cols={step >= 3 ? COLS / 2 : undefined} />
                      {step === 2 && <div className="atp-divider atp-divider-q" />}
                    </div>
                  </div>
                </div>

                <div className="atp-qkv-branch">
                  {step < 3 && (
                    <span className={`atp-weight-group${step >= 2 ? ' atp-fade-out' : ''}`}>
                      <span className="atp-op">×</span>
                      <span className="atp-weight-label">W<sub>K</sub> <span className="atp-weight-shape">(6×6)</span></span>
                      <span className="atp-op">=</span>
                    </span>
                  )}
                  <div className="atp-matrix-block">
                    <span className="atp-block-label atp-label-k atp-label-left">K: Key，别人怎么找到我？</span>
                    <div className="atp-matrix-container">
                      <MatrixView matrix={K} className="atp-matrix-k" cols={step >= 3 ? COLS / 2 : undefined} />
                      {step === 2 && <div className="atp-divider atp-divider-k" />}
                    </div>
                  </div>
                </div>

                <div className="atp-qkv-branch">
                  {step < 3 && (
                    <span className={`atp-weight-group${step >= 2 ? ' atp-fade-out' : ''}`}>
                      <span className="atp-op">×</span>
                      <span className="atp-weight-label">W<sub>V</sub> <span className="atp-weight-shape">(6×6)</span></span>
                      <span className="atp-op">=</span>
                    </span>
                  )}
                  <div className="atp-matrix-block">
                    <span className="atp-block-label atp-label-v atp-label-left">V: Value，我找到别人后，对它施加怎样的影响？</span>
                    <div className="atp-matrix-container">
                      <MatrixView matrix={V} className="atp-matrix-v" cols={step >= 3 ? COLS / 2 : undefined} />
                      {step === 2 && <div className="atp-divider atp-divider-v" />}
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>

        <aside className="atp-controls">
          <section className="ctl-block">
            <div className="ctl-title">
              <span className="dot" />
              操作区
            </div>
            <div className="step-status">
              <span className="step-count">
                STEP {step} / {MAX_STEP}
              </span>
              <span className="step-name">{STEP_LABELS[step]}</span>
            </div>
            <div className="step-track">
              {Array.from({ length: MAX_STEP + 1 }, (_, i) => (
                <span
                  key={i}
                  className={`step-seg${step > i ? ' done' : ''}`}
                />
              ))}
            </div>
            <div className="step-buttons">
              <button
                className="step-btn"
                onClick={handlePrev}
                disabled={step === 0}
              >
                上一步
              </button>
              <button
                className="step-btn primary"
                onClick={handleNext}
                disabled={step === MAX_STEP}
              >
                下一步
              </button>
              <button
                className="step-btn ghost"
                onClick={handleReset}
                disabled={step === 0}
              >
                重置
              </button>
            </div>
          </section>
        </aside>
      </div>
    </div>
  )
}
