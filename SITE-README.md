# The Evening Reel

Classic Films. Deeper Stories. Source for theeveningreel.com.

- Built with Jekyll for free GitHub Pages hosting. Also builds on Netlify with the same Gemfile (build command `jekyll build`, publish folder `_site`).
- Videos are embedded from YouTube and Dailymotion. No video files are stored here.
- See `ADDING-A-MOVIE.md` for adding films.

## Feeds and SEO

- `/pinterest-feed.xml`: RSS 2.0 feed for Pinterest. One entry per published film that has its pin image.
- `/feed/movies.xml`: standard Atom feed from jekyll-feed.
- `/sitemap.xml` and `/robots.txt` are generated automatically.

## Temporary GitHub Pages address

To preview at `theeveningreel.github.io/theeveningreel/` before the domain is connected, set `baseurl: "/theeveningreel"` in `_config.yml`. Set it back to `""` when the custom domain is connected. Canonical links, QR codes and the Pinterest feed always use theeveningreel.com.
