# The Evening Reel

Classic Films. Deeper Stories. Source for theeveningreel.com.

- Built with Jekyll for free GitHub Pages hosting. Also builds on Netlify with the same Gemfile (build command `jekyll build`, publish folder `_site`).
- Videos are embedded from YouTube. No video files are stored here.
- See `ADDING-A-MOVIE.md` for adding films and `ADDING-A-SHORT.md` for adding Did You Know? Shorts.

## Feeds and SEO

- `/pinterest-feed.xml`: RSS 2.0 feed for Pinterest. One entry per published film (pin image or thumbnail) and one per Did You Know? Short (vertical thumbnail).
- `/feed/movies.xml`: standard Atom feed from jekyll-feed.
- `/sitemap.xml` and `/robots.txt` are generated automatically.

## Temporary GitHub Pages address

To preview at `theeveningreel.github.io/theeveningreel/` before the domain is connected, set `baseurl: "/theeveningreel"` in `_config.yml`. Set it back to `""` when the custom domain is connected. Canonical links, QR codes and the Pinterest feed always use theeveningreel.com.

## Site structure

| Section | Page | Content lives in | How to add |
|---|---|---|---|
| Movie Library | `/library/` | `_movies/` | One file per film. See `ADDING-A-MOVIE.md`. |
| Documentaries | `/documentaries/` | `_movies/` | A normal movie file with `"Documentaries"` in `genres`. |
| Vintage TV | `/vintage-tv/` | `_vintage_tv/` | Same template as a movie. |
| Film History | `/film-history/` | `_film_history/` | Copy `_templates/article-template.md`. Link films with `related_movies`. |
| Did You Know? | `/did-you-know/` | `_shorts/` | Copy `_templates/short-template.md`. See `ADDING-A-SHORT.md`. |
| Contact Us | `/contact/` | `contact.html` | Tally form KplNMD. |

Sections with no content show an Opening Soon marquee until the first item is added.

## Do not change

- Movie and Short file names once live. They form the page address and the Pinterest feed's unique ID, so renaming creates duplicate pins.
- `url` in `_config.yml` and the feed address `/pinterest-feed.xml`, which Pinterest is connected to.
