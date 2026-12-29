# How to Display Grafana Dashboards on OptiSigns

Article URL: https://support.optisigns.com/hc/en-us/articles/55447693635731-How-to-Display-Grafana-Dashboards-on-OptiSigns
Last Updated: 2026-12-28T18:19:10Z

### In this article, we'll show you how to display a Grafana dashboard on your OptiSigns screens.

- [What You'll Need and How It Works](#WhatYoullNeed)
- [Create a Service Account in Grafana](#CreateAServiceAccountInGrafana)
- [Add a Grafana Connection in OptiSigns](#AddAGrafanaConnectionInOptiSigns)
- [Create a Grafana App in OptiSigns](#CreateAGrafanaAppInOptiSigns)
- [Troubleshooting and Frequently Asked Questions](#Troubleshooting)

With the Grafana app, you can show a Grafana dashboard on any OptiSigns screen. Once it is set up, the dashboard appears by itself, and nobody has to log in on the screen.

---

## What You'll Need

- An OptiSigns account on the [Pro Plus plan or higher](https://www.optisigns.com/pricing)
- An [OptiSigns-enabled device](https://support.optisigns.com/hc/en-us/articles/360021855653), set up and paired with a screen ([see our Getting Started guide](https://support.optisigns.com/hc/en-us/articles/18823504383891))
- A Grafana instance, either [Grafana Cloud](https://grafana.com/products/cloud/) or self-hosted
- Admin rights in Grafana
- A dashboard you want to display

|  |
| --- |
| **NOTE** |
| Only team admins can add a Grafana connection. If you are not a team admin, ask one to add it for you. Once it exists, you can build the app and use it on your screens. |

---

## How It Works

You add a Grafana connection to OptiSigns once, then create a Grafana app for each dashboard you want to show. Your dashboard reaches the screen in one of two ways:

- **Image mode** - OptiSigns takes a picture of the dashboard and sends it to your screens, on a schedule you choose.
- **Live mode** - The screen opens Grafana itself and shows the live dashboard.

When you enter your Grafana address, OptiSigns checks where it runs and shows you the right setup:

| Your Grafana | Token Needed | What the Screen Shows |
| --- | --- | --- |
| Grafana Cloud | Yes | Images |
| Self-hosted, and OptiSigns can reach it | Yes | Images or the live dashboard |
| Self-hosted, and only your network can reach it | No | The live dashboard |
| A public dashboard link | Usually not | The public dashboard |

If your setup needs a token, start with the next section. If not, go to [Add a Grafana Connection in OptiSigns](#AddAGrafanaConnectionInOptiSigns).

---

## Create a Service Account in Grafana

OptiSigns uses a service account to read your dashboards. It belongs to your Grafana rather than to a person, so nobody's password is involved.

### Create the Service Account

In Grafana, open **Administration**, then **Users and access**, then **Service accounts**.

![Grafana menu with Administration and Users and access open, Service accounts highlighted](https://support.optisigns.com/hc/article_attachments/55447637222419)

Click **Add service account**.

![Grafana Service accounts page with the Add service account button highlighted](https://support.optisigns.com/hc/article_attachments/55447662957459)

Enter a **Display name** you will recognize later, set **Role** to **Viewer**, and click **Create**. OptiSigns does not need more than the Viewer role.

![Grafana Create service account form with the Role dropdown open and Viewer selected](https://support.optisigns.com/hc/article_attachments/55447652730899)

### Generate a Token

Open the service account you created and click **Add service account token**.

![Grafana service account page with the Add service account token button highlighted](https://support.optisigns.com/hc/article_attachments/55447652798483)

Enter a **Display name** and leave **No expiration** selected. If your security policy requires an expiration date, set one here. Then click **Generate token**.

![Grafana Add service account token dialog with No expiration set and Generate token highlighted](https://support.optisigns.com/hc/article_attachments/55447694278931)

Copy the token and store it somewhere safe. You will paste it into OptiSigns in the next section.

![Grafana token created dialog with the token value and Copy to clipboard highlighted](https://support.optisigns.com/hc/article_attachments/55447621366163)

|  |
| --- |
| **IMPORTANT** |
| Grafana shows the token only once. If you lose it, generate a new one and update your OptiSigns connection. If you set an expiration date, replace the token before that date, or your images will stop updating. |

---

## Add a Grafana Connection in OptiSigns

In OptiSigns, click your avatar at the top right, then **More**, then **Integrations**. Click **Add Connection**.

![OptiSigns Integrations page with the Add Connection button highlighted](https://support.optisigns.com/hc/article_attachments/59044559717139)

Search for **Grafana** and select it.

![Add a connection dialog searched for Grafana, with the Grafana option highlighted](https://support.optisigns.com/hc/article_attachments/59044559718163)

Fill in the first two fields:

- **Name** - Anything that tells this connection apart from another one. It does not appear on your screens.
- **Grafana URL** - The address of your Grafana, such as `https://acme.grafana.net`, or a public dashboard link. Do not paste the link to a regular dashboard here. You will choose the dashboard later, in the app.

OptiSigns checks the address and shows what it found under the URL. Follow the section below that matches your Grafana.

### If You Use Grafana Cloud

Paste your token into **Service-account token (Viewer)**. The connection test runs by itself.

Wait for the test to show **Connection verified**, then click **Add**.

![Add Grafana Connection form for Grafana Cloud with a verified connection test and Add highlighted](https://support.optisigns.com/hc/article_attachments/59044574651795)

|  |
| --- |
| **NOTE** |
| Grafana Cloud works in Image mode only. It does not allow its dashboards to load inside other pages, so Live mode is not available. |

### If OptiSigns Can Reach Your Self-Hosted Grafana

If your Grafana is open to the internet, the form says **We can reach this Grafana from the internet**. Leave **OptiSigns, over the internet** selected and click **Next**.

![Add Grafana Connection form asking who can reach this Grafana, with both options highlighted](https://support.optisigns.com/hc/article_attachments/59044559720595)

Paste your token. The connection test runs by itself and shows whether **Image mode** and **Live mode** are ready. You need at least one of them.

![Grafana setup with a verified test showing Image mode and Live mode ready, and Add highlighted](https://support.optisigns.com/hc/article_attachments/59044559721363)

- **Image mode** needs Grafana's image renderer service. If the test asks you to install it, follow [Grafana's image rendering guide](https://grafana.com/docs/grafana/latest/setup-grafana/image-rendering/), then click **Re-test**.
- **Live mode** needs a few lines in your Grafana configuration. Click **Set up Live mode**, copy the lines into your configuration, restart Grafana, and click **Re-test**. Your screens also need to be able to reach your Grafana.

Click **Add** to save the connection.

### If Your Grafana Is Behind a Firewall or Cloudflare

The form tells you that OptiSigns cannot connect to your Grafana yet, and asks who can reach it. You have two choices:

- **OptiSigns, over the internet** - You allow OptiSigns through your firewall, and OptiSigns sends images to your screens. Continue with the steps below.
- **Only my network** - Your screens open Grafana themselves. Follow [If Only Your Network Can Reach Grafana](#IfOnlyYourNetworkCanReachGrafana) instead.

![Add Grafana Connection form for a Grafana behind Cloudflare, with OptiSigns, over the internet selected](https://support.optisigns.com/hc/article_attachments/59044574655507)

Select **OptiSigns, over the internet** and click **Next**. Then select **Connect from OptiSigns' static IP**.

![Grafana setup with the Connect from OptiSigns' static IP section highlighted](https://support.optisigns.com/hc/article_attachments/59044574656787)

Click **Find the IP address**, or see [Whitelist OptiSigns IP Addresses & Ports](https://support.optisigns.com/hc/en-us/articles/360047275934), and allow that address in your firewall or in Cloudflare. If you use Cloudflare Access, add a **Bypass** policy for it.

Paste your token. When the test shows **Connected through OptiSigns' static IP**, click **Add**.

|  |
| --- |
| **NOTE** |
| The static IP is available on the Pro Plus and Engage plans. It works with `https://` addresses on the standard port (443), and it cannot get past a login page in front of Grafana. |

### If Only Your Network Can Reach Grafana

This is the setup for a Grafana on a private address such as `192.168.4.82`, or on a name that only works inside your network. Your screens open Grafana themselves, so they need to be on a network that can reach it. You do not need a token.

Make sure **Only my network** is selected and click **Next**.

![Add Grafana Connection form for a private address with Only my network selected and Next highlighted](https://support.optisigns.com/hc/article_attachments/59044559723539)

The next page has three parts, which need access to your Grafana server's settings:

![Grafana setup page with the configuration lines, the restart step and the check from your network](https://support.optisigns.com/hc/article_attachments/59044559727763)

**Add the lines to your Grafana configuration.** Choose **grafana.ini** or **Docker / Kubernetes** to match how you run Grafana, then click **Copy** and paste the whole block into your configuration. It lets Grafana accept a signed sign-in from OptiSigns. Your own Grafana logins stay as they are.

**Restart Grafana** so it picks up the new settings.

**Check it from your screens' network.** On a computer on the same network as your screens, click **Open Grafana to check**. You should see Grafana, not its login page. Then select **I opened Grafana and it loaded without a login page** and click **Add**.

A few things to know:

- Use `https://` where you can, with a certificate your screens trust. A self-signed certificate will not load.
- An `http://` address works on Android and Windows/Mac players, but not in the Web Player.
- Your Grafana server needs to reach the OptiSigns address on the `jwk_set_url` line, so it can check the sign-in.
- After the first screen connects, you will see a user named `optisigns-signage` in Grafana. That is your OptiSigns screens signing in.

### If You Use a Public Dashboard Link

In Grafana, share the dashboard externally and copy its link. Older versions call this a public dashboard. See [Grafana's guide to shared dashboards](https://grafana.com/docs/grafana/latest/dashboards/share-dashboards-panels/shared-dashboards/). The link contains `/public-dashboards/`.

Paste the link into **Grafana URL** and click **Add**.

![Add Grafana Connection form with a public dashboard link and the Add button highlighted](https://support.optisigns.com/hc/article_attachments/59044574664211)

|  |
| --- |
| **IMPORTANT** |
| Anyone who has a public dashboard link can see the dashboard. |

If a firewall or Cloudflare protects your Grafana, the form asks how your screens should show the dashboard:

- **Open the public link on each screen** - Your firewall needs to let your screens in.
- **Show it as images from OptiSigns** - Your firewall needs to let OptiSigns in, and you need a token. Click **Next** and follow [If Your Grafana Is Behind a Firewall or Cloudflare](#IfYourGrafanaIsBehindAFirewallOrCloudflare). You then choose the dashboard in the app.

---

## Create a Grafana App in OptiSigns

Go to **Files/Assets**, click **Apps**, then search for **Grafana** and select it.

![Add App dialog searched for Grafana, with the Grafana app tile highlighted](https://support.optisigns.com/hc/article_attachments/59044574665235)

Fill in the **Connect** and **Dashboard** sections:

- **Name** - What the asset is called in your Files/Assets list. It does not appear on your screens.
- **Grafana connection** - The connection you added. Team admins can also choose **New Grafana connection** here to add one without leaving the form.
- **Dashboard** - The dashboard to show, from the list your service account can see.
- **Single panel ID (optional)** - Leave this blank to show the whole dashboard. To fill the screen with one panel, enter its ID. You can find it in Grafana's address bar when you view that panel.

![Grafana app form with the Grafana connection field highlighted](https://support.optisigns.com/hc/article_attachments/59044559733651)

If only your network can reach your Grafana, you will see **Dashboard link** instead of a list. Open the dashboard in Grafana, copy the address from your browser's address bar, and paste it there. Shortened links, snapshots, and playlist links do not work.

![Grafana app form for a private Grafana, with the Dashboard link field in the Dashboard section](https://support.optisigns.com/hc/article_attachments/59044559736339)

A connection made from a public dashboard link already points to its dashboard, so there is nothing to choose.

### Display Settings

Click **Display** to open it:

- **Time range** - How far back the dashboard looks: **Last 1 hour**, **Last 6 hours** (the default), **Last 24 hours**, or **Last 7 days**.
- **Theme** - **Dark** (the default) or **Light**.

![Grafana app Display section with the Time range and Theme dropdowns](https://support.optisigns.com/hc/article_attachments/59044559737875)

In Image mode, you will also see:

- **Refresh interval** - How often the screen gets a new image. The default is 600 seconds (10 minutes). You can set it from 300 seconds (5 minutes) to 3600 seconds (1 hour).
- **Image quality** - **Standard** or **High (HiDPI)**. Choose High for a 4K screen, or when text looks soft.
- **Show "as of" freshness stamp** - Adds a small time stamp, so viewers can tell how current the image is.

Public dashboard links have no display settings. Change the time range and theme in Grafana instead.

### Render Mode

OptiSigns chooses the render mode from your connection. To change it, click **Advanced** and choose **Image mode (OptiSigns renders it)** or **Live mode (the screen loads Grafana)**. This section does not appear for a Grafana that only your network can reach, or for a public dashboard link.

![Grafana app Advanced section with the Render mode dropdown set to Live mode](https://support.optisigns.com/hc/article_attachments/59044559738515)

### Save and Preview

Click **Save**. The app stays open so you can keep adjusting it.

In Image mode, the preview appears after the first save. For a Grafana that only your network can reach, it may say **Preview not available**. Click **Open in Browser** from a computer on that network to check the dashboard.

![Grafana app preview showing Preview not available with the Open in Browser button highlighted](https://support.optisigns.com/hc/article_attachments/59044559742867)

### Assign the App to a Screen

Go to **Screens** and click **Edit** on the screen you want to use.

![OptiSigns Screens list with the Edit button highlighted](https://support.optisigns.com/hc/article_attachments/59044559744531)

Set **Content Type** to **Asset**, choose your Grafana app, and click **Save**.

![Edit Screen dialog with Content Type set to Asset](https://support.optisigns.com/hc/article_attachments/59044574683667)

You can also add the app to a [Playlist](https://support.optisigns.com/hc/en-us/articles/28295104605843) or [Schedule](https://support.optisigns.com/hc/en-us/articles/360016981853).

---

## Troubleshooting

Here are a few of the more common issues our customers may face when using the Grafana app, and how to solve them.

#### "Grafana rejected this token."

The token has expired, was revoked, or belongs to a different Grafana. Check that the **Grafana URL** is the Grafana where you created the service account. If it is, generate a new token and update the connection.

#### "Cloudflare didn't let us through" or "A firewall didn't let us through"

Something in front of your Grafana stopped OptiSigns. Follow [If Your Grafana Is Behind a Firewall or Cloudflare](#IfYourGrafanaIsBehindAFirewallOrCloudflare). If you have already allowed the static IP, check the address in your rule and click **Re-test**. A **Cloudflare Ray ID** in the result helps your Cloudflare administrator find the block.

#### "We couldn't reach this Grafana Cloud instance. It may be asleep."

Open your Grafana in a browser once to wake it, then click **Re-test**.

#### The Add Button Is Greyed Out

The form needs something before it can save. Next to **Add**, or when you point to it, you will see what is missing. The usual reasons are:

- The connection test has not passed yet.
- Neither Image mode nor Live mode is ready.
- You have not selected **I opened Grafana and it loaded without a login page**.

#### My Dashboard Is Not in the List

In Grafana, check that the service account has access to the folder the dashboard is in. If you use Grafana Cloud, open it once to wake it. Then click **Try again** in the list.

#### My Screen Shows Grafana's Login Page

Grafana is not accepting the sign-in from OptiSigns. Check that you added the whole block to the configuration file Grafana loads, that you restarted Grafana afterwards, and that your Grafana server can reach the address on the `jwk_set_url` line. A Grafana upgrade can also remove the block.

#### My Screen Says "Dashboard unavailable"

The screen could not load your Grafana. Check that Grafana is running, that the screen is on a network that can reach it, and that its certificate is trusted.

#### My Screen Shows an Old Image or Says "Data unavailable"

OptiSigns could not get a new image. Your screen keeps the last one it received, or says **Data unavailable** if it never had one. Check that Grafana and its image renderer are running, and that the token still works. If you use the static IP, check that your firewall still allows it and that your plan still includes it.

---

## Frequently Asked Questions

#### How Often Does the Dashboard Update?

In Image mode, the screen gets a new image at every refresh interval. In Live mode, the dashboard updates on the refresh set in Grafana. The screen also reloads the dashboard about every 8 hours.

#### Which Players Can Show My Dashboard?

| Your Setup | Android and Windows/Mac Players | Web Player |
| --- | --- | --- |
| Image mode | Yes | Yes |
| Live mode, `https://` address | Yes | Only if the browser can reach your Grafana and embedding is allowed |
| Live mode, `http://` address | Yes | No |
| Public link on Grafana Cloud or your own network | Yes | No |

A public link on a self-hosted Grafana also plays in the Web Player, unless that Grafana blocks embedding. The connection form tells you if it does.

#### How Do I Change a Connection Later?

Go to **Integrations** and select **Grafana** under **Your connections**. Open the three-dot menu next to the connection and click **Edit**. Team admins can also click **Edit connection** in the Grafana app.

#### Is My Token Safe?

OptiSigns uses the token only on its own servers. It is never sent to a screen.

---

## Contact Support

Visit the [OptiSigns Help Center](https://support.optisigns.com/hc/en-us) or contact [support@optisigns.com](mailto:support@optisigns.com) for additional help with the Grafana app.

---

## Related Articles

- [How to Display Datadog Dashboards on OptiSigns](https://support.optisigns.com/hc/en-us/articles/56493703696659?ref=related)
- [How to Display Databricks Dashboards on OptiSigns](https://support.optisigns.com/hc/en-us/articles/53952018650515?ref=related)
- [How to Display a Snowflake Dashboard with OptiSigns](https://support.optisigns.com/hc/en-us/articles/53028011485715?ref=related)
- [Broadcast: Send Scheduled Snapshots of Your Dashboards](https://support.optisigns.com/hc/en-us/articles/55416185869331?ref=related)
