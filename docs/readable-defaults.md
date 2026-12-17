# Readable by default / 默认大字紧排

The zoya-screen profile is the default anywhere no explicit profile is selected:
new figures, the shared layout helpers, exports, the Graphviz screen example,
and the unqualified SVG checker. The standard style compiler uses the same
tokens for the Matplotlib, draw.io and Inkscape outputs. The default width
is 160 mm, not a rule restricting coordinates or scientific geometry.

- **Share roles, not hand-tuned numbers:** normal text 9.4 pt, panel tags
  12 pt, headings 11 pt, notes 8.2 pt; compact panel gutters are configured
  centrally. Use Fig(), fig.content_ax() and fig.columns(n). Keep
  explicit fig.ax(x,y,w,h) for specialized geometry.
- **Check display size:** fig.preview_report() uses the renderer to
  measure text and estimates nominal text pixels at 600, 660 and 800 px.
  fig.save(..., preview=True) writes a JSON receipt. These estimates are
  font em sizes, not exact glyph ink height or a scientific judgment.
- **Keep data bounds:** a compact canvas comes from rearranging columns
  and annotations. No limit or aspect ratio is silently shortened, and
  no “tight crop” is applied on save. Read the SVG/PDF check and inspect
  the sample raster at the displayed width.
- **Opt into print:** ZOYAPLOT_PROFILE=zoya-paper or paper requests the
  corresponding print style. none selects the legacy bare tokens.
  personal opts into the existing local profile without modifying it.

## Measured examples

Measured from the actual generated figures. “600/660/800 minimum” is the
smallest nominal text size, in pixels, if displayed at those widths.

| Example | Canvas | 600 / 660 / 800 minimum | Off-canvas text |
|---|---|---|---|
| First synthetic signal | 160 × 59 mm | 11.11 / 12.22 / 14.82 px | 0 |
| Ring geometry diagnostic | 160 × 64.5 mm | 10.85 / 11.93 / 14.46 px | 0 |
| Graphviz research framework | 160 × 87 mm | 10.85 / 11.93 / 14.46 px | 0 |

The former 160 × 99.5 mm framework is still available via --style paper.
Both were compared at a width of 660 px: display height went from 410 to
359 px. Reflowing four columns into three freed space for larger text.
All three demonstrations use synthetic data or diagrams.

This does not retroactively redesign every old manuscript in the
gallery. Older dense publication recipes keep their explicit print styles.
The checks exercise the new default and verify that preview reporting does
not modify explicit axis limits.
