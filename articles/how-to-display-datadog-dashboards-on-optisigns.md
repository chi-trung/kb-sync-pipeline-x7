# How to Display Datadog Dashboards on OptiSigns

Article URL: https://support.optisigns.com/hc/en-us/articles/56493703696659-How-to-Display-Datadog-Dashboards-on-OptiSigns
Last Updated: 2026-12-28T18:18:48Z

### In this article, we'll show you how to display a live Datadog dashboard on your OptiSigns screens.

- [What You'll Need and How It Works](#WhatYoullNeed)
- [Prepare Your Datadog Organization](#PrepareYourDatadogOrganization)
- [Add a Datadog Connection in OptiSigns](#AddADatadogConnectionInOptiSigns)
- [Create a Datadog App in OptiSigns](#CreateADatadogAppInOptiSigns)
- [Troubleshooting and Frequently Asked Questions](#Troubleshooting)

With the Datadog app, you can display a live Datadog dashboard on any OptiSigns screen. Nobody has to log in on the screen, and there is no refresh to set.

---

## What You'll Need

- An OptiSigns account on the [Pro Plus plan or higher](https://www.optisigns.com/pricing)
- An [OptiSigns-enabled device](https://support.optisigns.com/hc/en-us/articles/360021855653), set up and paired with a screen ([see our Getting Started guide](https://support.optisigns.com/hc/en-us/articles/18823504383891))
- A Datadog dashboard you want to display
- A Datadog admin who can turn on embed sharing for your organization
- A Datadog user whose role has the **Dashboards Read** and **Shared Dashboards Embed Write** permissions

From Datadog, you will collect three values:

- Your **Datadog site**
- An **API key**
- An **application key**

|  |
| --- |
| **NOTE** |
| Only team admins can open the **Integrations** page in OptiSigns. If you are not a team admin, ask one to add the Datadog connection for you. Once it exists, you can build the app and use it on your screens. |

---

## How It Works

You add a Datadog connection to OptiSigns once, then create a Datadog app for each dashboard you want to show.

When you save the app, OptiSigns uses your keys to create a secure embed of the dashboard in Datadog. Your screen shows that embed, and Datadog keeps the data live. Your keys are stored encrypted on OptiSigns' servers and never reach the screen.

There are two limits to know about:

- Template variables are not supported. Every screen showing the same app shows the same view of the dashboard.
- Datadog allows up to 1,000 secure embeds per dashboard. Each Datadog app uses one, no matter how many screens show it.

---

## Prepare Your Datadog Organization

### Find Your Datadog Site

Datadog runs several regional sites, and OptiSigns needs to know which one your organization is on. The quickest way to tell is the address in your browser. For example, **app.datadoghq.com** is **US1**, and **us5.datadoghq.com** is **US5**.

![Browser address bar showing the Datadog web address app.datadoghq.com](https://support.optisigns.com/hc/article_attachments/56493680004499)

You can also click your avatar in Datadog. The site is shown under **Current Organization**. This menu is also where you open **Organization Settings** for the next steps.

![Datadog account menu showing the organization's site as US1 - East](https://support.optisigns.com/hc/article_attachments/56493695889427)

### Turn On Embed Sharing

This part needs a Datadog admin. In Datadog, go to **Organization Settings**, then click **Public Sharing**.

![Datadog Organization Settings search with the Public Sharing result highlighted](https://support.optisigns.com/hc/article_attachments/56493726680211)

On the **Settings** tab, find **Shared Dashboards** and make sure **Embed** is turned on. OptiSigns only needs **Embed**, so the other share types can stay as they are.

![Shared Dashboards share types with the Embed toggle turned on](https://support.optisigns.com/hc/article_attachments/56493704883603)

### Check Your Role's Permissions

The person who creates the keys needs two permissions:

- **Dashboards Read**
- **Shared Dashboards Embed Write**

To check a role, go to **Organization Settings**, then **Roles**. Open the role and filter its permissions by **dashboard**.

![Datadog role permissions with Dashboards Read and Shared Dashboards Embed Write enabled](https://support.optisigns.com/hc/article_attachments/56493705076627)

The Datadog Admin and Datadog Standard roles have both permissions. The Datadog Read Only role does not.

### Create an API Key

In **Organization Settings**, open **API Keys** and click **New Key**. Give the key a name you will recognize later, such as **OptiSigns**.

![Datadog API Keys page with the New Key button highlighted](https://support.optisigns.com/hc/article_attachments/56493696697619)

Click **Copy** and keep the key somewhere safe. You will paste it into OptiSigns later.

![New API Key dialog with the key value hidden and the Copy button highlighted](https://support.optisigns.com/hc/article_attachments/56493705344275)

|  |
| --- |
| **NOTE** |
| By default, only Datadog admins can create API keys. If you are not an admin, you can copy an existing API key from the same page instead. |

### Create an Application Key

In **Organization Settings**, open **Application Keys** and click **New Key**. Give it a name you will recognize.

Scopes are optional. A key with no scopes has the same permissions as the user who owns it. If you do set scopes, include both of these:

- **dashboards\_read**
- **dashboards\_embed\_share**

![Application key scopes with dashboards_embed_share and dashboards_read selected](https://support.optisigns.com/hc/article_attachments/56493713302419)

Click **Copy** right away. Datadog only shows an application key once, so if you close the dialog without copying it, you will need to create a new one.

![New application key dialog with the key hidden, its scopes listed and the Copy button highlighted](https://support.optisigns.com/hc/article_attachments/56493705803795)

|  |
| --- |
| **IMPORTANT** |
| An application key belongs to the Datadog user who created it. If that user is deactivated, Datadog can stop showing data in the dashboard. A key owned by a shared service account avoids this. |

---

## Add a Datadog Connection in OptiSigns

In OptiSigns, click your avatar at the top right, then **More**, then **Integrations**. Click **Add Connection**.

![OptiSigns Integrations page with the Add Connection button highlighted](https://support.optisigns.com/hc/article_attachments/59044540594323)

Search for **Datadog** and select it.

![Add a connection dialog searched for Datadog, with the Datadog option highlighted](https://support.optisigns.com/hc/article_attachments/59044540595475)

Fill in the form:

- **Name** - Anything that tells this connection apart from another one.
- **Datadog site** - The site you found earlier. **US1** is selected to start with, so change it if your organization is on another site.
- **API Key** - The API key you copied.
- **Application Key** - The application key you copied.

![Add Datadog Connection dialog with Name, Datadog site, API Key and Application Key fields](https://support.optisigns.com/hc/article_attachments/59044540596627)

These are the sites you can choose from:

![Datadog site list showing US1, US3, US5, EU1, AP1, AP2, UK1 and the government sites](https://support.optisigns.com/hc/article_attachments/59044540596883)

|  |
| --- |
| **IMPORTANT** |
| The site cannot be changed after the connection is created. If you pick the wrong one, delete the connection and add it again. |

Click **Add**. OptiSigns checks the keys with Datadog and only saves the connection if Datadog accepts them. The new connection then appears in your list.

---

## Create a Datadog App in OptiSigns

Go to **Files/Assets** and click **Apps**.

![Files/Assets page with the Apps button highlighted](https://support.optisigns.com/hc/article_attachments/56493682488211)

Search for **Datadog** and select the **Datadog** app.

![Add App dialog searched for Datadog, with the Datadog app card highlighted](https://support.optisigns.com/hc/article_attachments/56493714519059)

Fill in the **Connect** and **Dashboard** sections:

- **Name** - What the asset is called in your Files/Assets list. It does not appear on your screens.
- **Datadog Connection** - The connection you added. Team admins can also choose **New Datadog connection** here to add one without leaving the form.
- **Dashboard** - The dashboard to show. The list comes from the connection you selected.

![Datadog app form with the Connect and Dashboard sections filled in](https://support.optisigns.com/hc/article_attachments/56493728945555)

Click **Display** to open it, then choose how the dashboard looks:

- **Time range** - How much history the dashboard shows, from **Last 15 minutes** to **Last 3 months**. The default is **Last 1 hour**.
- **Theme** - **Dark** (the default), **Light**, or **System**.
- **TV mode** - Fits the whole dashboard on the screen, with no scrolling. It is off by default.

![Datadog app Display section with Time range, Theme and TV mode](https://support.optisigns.com/hc/article_attachments/56493729114771)

Click **Save**. The app stays open and shows a preview of your dashboard, so you can check it before it goes on a screen.

Then assign the app to a screen, or add it to a [Playlist](https://support.optisigns.com/hc/en-us/articles/28295104605843) or [Schedule](https://support.optisigns.com/hc/en-us/articles/360016981853).

---

## Troubleshooting

Here are a few of the more common issues our customers may face when using the Datadog app, and how to solve them.

#### "Datadog rejected the API key or application key for this site."

This appears when you add or update a connection. Check these in order:

- The **Datadog site** matches the address you see in your browser when you use Datadog.
- Both keys were copied in full, and each is in the right field.
- The application key can read dashboards. Its owner needs the **Dashboards Read** permission, and a key with scopes needs **dashboards\_read**.

#### "Datadog rejected this connection."

This appears when you save the app. OptiSigns could reach your dashboards but was not allowed to embed one. Check these in Datadog:

- **Embed** is turned on under **Public Sharing**.
- The owner of the application key has the **Shared Dashboards Embed Write** permission.
- A key with scopes includes **dashboards\_embed\_share**.

#### "This dashboard has reached the Datadog limit of 1000 secure embeds."

Delete any Datadog apps for this dashboard that you no longer use in OptiSigns, which also removes their embeds. You can also remove unused embeds in Datadog, under **Public Sharing**, then **Shared Dashboards**. Then save the app again.

#### "This connection cannot be read. Delete it and create it again."

OptiSigns can no longer read the saved keys. Delete the connection and add it again. Then open each Datadog app that used it, select the new connection and the dashboard, and click **Save**.

#### "This Datadog asset was not set up correctly. Delete it and create it again."

Delete the app from Files/Assets, create it again, and assign the new one to your screens.

#### My Dashboard Is Not in the List

The list shows the dashboards your application key can read. If one is missing, the owner of the key may not have access to it in Datadog. Give that user access, or use a key from a user who has it.

#### My Screen Stopped Showing the Dashboard

First, open the dashboard in Datadog to make sure it still exists, and check that **Embed** is still turned on under **Public Sharing**. Then open the app in OptiSigns and click **Save**. If the embed was deleted in Datadog, saving creates it again.

If the screen shows **Waiting for network — retrying**, check the device's internet connection.

If the Datadog user who owned the application key was deactivated, add a new connection with keys from an active user. Then open the app, select the new connection and the dashboard, and click **Save**.

---

## Frequently Asked Questions

#### How Do I Replace the Keys on a Connection?

Go to **Integrations** and select **Datadog** under **Your connections**. Open the three-dot menu next to the connection and click **Edit**. Paste the new keys and click **Update**. A key you leave blank stays as it is.

#### What Happens If I Delete a Connection?

OptiSigns first shows you which apps use it. Screens already showing those dashboards keep playing. The next time you edit one of those apps, you will need to select a connection and dashboard again.

#### Is My Dashboard Data Stored by OptiSigns?

No. Datadog draws the dashboard directly on your screen through the secure embed, and OptiSigns does not keep a copy of the data.

---

## Contact Support

Visit the [OptiSigns Help Center](https://support.optisigns.com/hc/en-us) or contact [support@optisigns.com](mailto:support@optisigns.com) for additional help with the Datadog app.

---

## Related Articles

- [How to Display Grafana Dashboards on OptiSigns](https://support.optisigns.com/hc/en-us/articles/55447693635731?ref=related)
- [How to Display Salesforce Dashboards and Reports on OptiSigns](https://support.optisigns.com/hc/en-us/articles/55895814798739?ref=related)
- [How to Display Databricks Dashboards on OptiSigns](https://support.optisigns.com/hc/en-us/articles/53952018650515?ref=related)
- [Broadcast: Send Scheduled Snapshots of Your Dashboards](https://support.optisigns.com/hc/en-us/articles/55416185869331?ref=related)
