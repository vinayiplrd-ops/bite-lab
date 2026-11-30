# BITE LAB Scopus refresh setup

1. In the [repository's Actions secrets settings](https://github.com/vinayiplrd-ops/bite-lab/settings/secrets/actions), add a repository secret called `SCOPUS_API_KEY` with your [Elsevier API key](https://dev.elsevier.com/apikey/manage). If Elsevier requires an institution token for off-campus access, add it as `SCOPUS_INST_TOKEN`. Enter both values directly in GitHub. The updater uses HTTPS request headers for credentials.
2. After the patch is on `main`, set **Settings → Pages → Build and deployment → Source** to **GitHub Actions**. The workflow deploys Pages directly because commits made by its built-in GitHub token do not trigger a branch-based Pages build.
3. In [Actions](https://github.com/vinayiplrd-ops/bite-lab/actions), select **Publish BITE LAB and refresh Scopus metrics**, run it on `main`, and check the workflow result and the live homepage.

The refresh runs daily at 08:47 IST (02:17 UTC) and can be run manually. It uses [Scopus Author Retrieval](https://dev.elsevier.com/documentation/AuthorRetrievalAPI.wadl) for author `57191253138`. It validates all three figures before editing `index.html` and commits only when a figure changes. A failed refresh leaves the last committed figures in place and reports the failure in Actions. Ordinary pushes to `main` deploy the site using the committed figures.

The refresh needs permission to push a normal commit to `main`. A branch rule requiring pull requests or blocking the workflow token will reject that push. If GitHub disables the schedule after 60 days without repository activity, re-enable the workflow in Actions.
