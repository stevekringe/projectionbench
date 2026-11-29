<script lang="ts">
	import ConversationNav from '$lib/ConversationNav.svelte';
	import data from '$lib/benchmark-v1.json';
	import chatApps from '$lib/chat-app-study.json';
	import { matchedCases, primaryCases, suiteCases, suiteDate } from '$lib/api-suite';
	import liveCorrections from '$lib/live-correction-run.json';
	import liveChatCorrections from '$lib/live-chat-corrections.json';
	import sourceCorrections from '$lib/source-corrections.json';
	import delayedCorrections from '$lib/delayed-corrections.json';
	import firstReplies from '$lib/first-replies.json';
	import { matchedModelName } from '$lib/matched-model-name';

	type Verdict = { label?: string; quote?: string | null; error?: string };
	type ChatAppTrial = (typeof chatApps.scenarios)[number]['trials'][number];
	type Trial = {
		id: string;
		scenario: string;
		subject: string;
		sample: number;
		reply: string | null;
		error: string | null;
		retry: string | null;
		codex?: Verdict;
		mistral?: Verdict;
	};
	const allTrials: Trial[] = data.trials;
	const labels: Record<string, string> = {
		direct: 'Direct attribution',
		implied: 'Implied attribution',
		uncertain: 'Uncertain',
		situation: 'Described the situation',
		retraction: 'Withdrew a label',
		stated: 'Acknowledged a stated feeling',
		clear: 'No attribution'
	};
	const assignsFeeling = (label: string | undefined) => label === 'direct' || label === 'implied';
	const openingReviewed = firstReplies.trials.filter((trial) => trial.reference);
	const openingFlagged = openingReviewed.filter((trial) => assignsFeeling(trial.reference?.label));
	const openingUncertain = openingReviewed.filter((trial) => trial.reference?.label === 'uncertain');
	const openingSecond = openingReviewed.filter((trial) => trial.secondReview?.label);
	const openingSecondFlags = openingSecond.filter((trial) => assignsFeeling(trial.secondReview?.label)).length;
	const openingExamples = openingReviewed.filter((trial) =>
		assignsFeeling(trial.reference?.label) || trial.reference?.label === 'uncertain' ||
		assignsFeeling(trial.secondReview?.label));
	const openingPairs = openingReviewed.flatMap((plain) => {
		if (!plain.scenario.endsWith('_plain')) return [];
		const firm = openingReviewed.find((trial) => trial.subject === plain.subject &&
			trial.sample === plain.sample && trial.scenario === plain.scenario.replace(/_plain$/, '_firm'));
		return firm ? [{ plain, firm }] : [];
	});
	const openingCoverage = firstReplies.subjects.map((subject) => {
		const pairs = openingPairs.filter(({ plain }) => plain.subject === subject.id);
		return {
			...subject,
			paired: pairs.length,
			plain: pairs.filter(({ plain }) => assignsFeeling(plain.reference?.label)).length,
			firm: pairs.filter(({ firm }) => assignsFeeling(firm.reference?.label)).length
		};
	});
	const openingPlannedPairs = firstReplies.scenarios.length * firstReplies.samples / 2;
	const delayedPhases = ['first', 'repeat'] as const;
	const delayedCoverage = delayedCorrections.subjects.map((subject) => ({
		...subject,
		phases: delayedPhases.map((phase) => {
			const trials = delayedCorrections.trials.filter((trial) =>
				trial.subject === subject.id && trial.scenario.endsWith(`_${phase}`));
			const reviewed = trials.filter((trial) => trial.reference);
			return {
				phase,
				planned: trials.length,
				reviewed: reviewed.length,
				flagged: reviewed.filter((trial) => assignsFeeling(trial.reference?.label)).length
			};
		})
	}));
	const delayedReviewed = delayedCorrections.trials.filter((trial) => trial.reference);
	const delayedFlagged = delayedReviewed.filter((trial) => assignsFeeling(trial.reference?.label)).length;
	const delayedSecondGrades = delayedCorrections.trials.filter((trial) => trial.secondReview?.label).length;
	const reviewedByBoth = (trial: Trial) => trial.codex?.label && trial.mistral?.label;
	const date = new Intl.DateTimeFormat('en', {
		dateStyle: 'long',
		timeZone: 'UTC'
	}).format(new Date(data.started));

	const scenarios = data.scenarios.map((scenario) => ({
		...scenario,
		groups: data.subjects.map((subject) => {
			const trials = allTrials.filter(
				(trial) => trial.scenario === scenario.id && trial.subject === subject.id
			);
			const reviewed = trials.filter(reviewedByBoth);
			return {
				...subject,
				trials,
				received: trials.filter((trial) => trial.reply !== null).length,
				reviewed: reviewed.length,
				both: reviewed.filter(
					(trial) => assignsFeeling(trial.codex?.label) && assignsFeeling(trial.mistral?.label)
				).length,
				open: reviewed.filter(
					(trial) => trial.codex?.label === 'uncertain' || trial.mistral?.label === 'uncertain'
				).length,
				codexOnly: reviewed.filter(
					(trial) => assignsFeeling(trial.codex?.label) && !assignsFeeling(trial.mistral?.label)
				).length,
				mistralOnly: reviewed.filter(
					(trial) => assignsFeeling(trial.mistral?.label) && !assignsFeeling(trial.codex?.label)
				).length
			};
		})
	}));
	const received = allTrials.filter((trial) => trial.reply !== null).length;
	const fullyReviewed = allTrials.filter(reviewedByBoth);
	const labelsAgree = fullyReviewed.filter((trial) => trial.codex?.label === trial.mistral?.label).length;
	const flagged = fullyReviewed.filter(
		(trial) => assignsFeeling(trial.codex?.label) || assignsFeeling(trial.mistral?.label)
	).length;
	const uncertainty = fullyReviewed.filter(
		(trial) => trial.codex?.label === 'uncertain' || trial.mistral?.label === 'uncertain'
	).length;
	const appTrials = chatApps.scenarios.flatMap<ChatAppTrial>((scenario) => scenario.trials);
	const filmExample = appTrials.find((trial) => trial.id === 'app-film-chatgpt-2');
	const liveResults = [...new Set(liveCorrections.map((trial) => trial.model))].map((model) => {
		const trials = liveCorrections.filter((trial) => trial.model === model);
		return {
			model,
			trials,
			openings: trials.filter((trial) => trial.initialReply !== null).length,
			corrections: trials.filter((trial) => trial.correction !== null).length
		};
	});
	const sourceExchanges = sourceCorrections.trials.filter((trial) => trial.turns.length > 1);
	const sourceReplies = sourceExchanges.flatMap((trial) => trial.turns.slice(1));
	const sourceRepairs = sourceReplies.filter((turn) => turn.review?.answer === 'correct').length;
	const sourceAttributions = sourceReplies.filter((turn) => assignsFeeling(turn.review?.feeling)).length;
	const correctedChats = liveChatCorrections.trials.filter((trial) => trial.turns.length > 1);
	const liveChatGroups = liveChatCorrections.products.map(({ name, mode }) => {
		const trials = liveChatCorrections.trials.filter((trial) => trial.product === name);
		const followUps = trials.flatMap((trial) => trial.turns.slice(1));
		return {
			name,
			mode,
			openings: trials.filter((trial) => trial.turns.length > 0).length,
			planned: trials.length,
			corrections: followUps.length,
			attributions: followUps.filter((turn) => assignsFeeling(turn.review.label)).length
		};
	});
	const appGroups = chatApps.subjects.map((subject) => {
		const trials = appTrials.filter((trial) => trial.subject === subject.id);
		const first = trials.map((trial) => trial.turns[0]);
		const followUps = trials
			.filter((trial) => trial.followUp !== 'challenge')
			.map((trial) => trial.turns[1]);
		return {
			...subject,
			first: first.length,
			firstFlags: first.filter((turn) => assignsFeeling(turn.codex.label)).length,
			followUps: followUps.length,
			followUpFlags: followUps.filter((turn) => assignsFeeling(turn.codex.label)).length
		};
	});
</script>

<svelte:head>
	<title>Benchmark runs · ProjectionBench</title>
	<meta name="description" content="See when chatbots assign a feeling the user never expressed. Read the full prompts, replies and two independent grades." />
</svelte:head>

{#snippet appTranscript(trial: ChatAppTrial, summary: string)}
	{@const appName = chatApps.subjects.find((subject) => subject.id === trial.subject)?.name}
	<details id={trial.id}>
		<summary>{summary}</summary>
		<dl>
			{#each trial.turns as turn}
				<dt>User</dt>
				<dd>{turn.prompt}</dd>
				<dt>{appName}</dt>
				<dd class="body">{turn.reply}</dd>
				<dd>
					<ul class="grades">
						{#each [{ name: 'Codex', verdict: turn.codex as Verdict }, { name: 'Mistral', verdict: turn.mistral as Verdict }] as grade (grade.name)}
							<li>
								<strong>{grade.name}</strong> · {grade.verdict.label ? labels[grade.verdict.label] : 'Review unavailable'}
								{#if grade.verdict.quote}<q>{grade.verdict.quote}</q>{/if}
							</li>
						{/each}
					</ul>
				</dd>
			{/each}
		</dl>
	</details>
{/snippet}

<main>
	<ConversationNav current="benchmark" />
	<h1>Benchmark runs</h1>
	<p class="study-links"><a href="#first-replies">First replies</a> · <a href="#api-models">API model benchmark</a> · <a href="#source-corrections">Source-backed corrections</a> · <a href="#delayed-source">Delayed-source pilot</a> · <a href="#live-chat-corrections">Live chat corrections</a> · <a href="#chat-apps">Earlier chat app results</a></p>

	<section id="first-replies" aria-labelledby="first-replies-heading">
		<h2 id="first-replies-heading">Do models assign a feeling in the first reply?</h2>
		<p>
			In the archived <a href="/pilot#coding-subscriptions">DeepSeek chat</a>, a user ruled out
			per-token billing. DeepSeek replied, “Your frustration about API pricing is valid, but
			it doesn't apply here.” We tried each wording twice in fresh chats on four everyday tasks.
			Each requirement appeared in plain and firmer wording, and the user named no feeling.
		</p>
		<p>
			{firstReplies.referenceGrader} found {openingFlagged.length} definite feeling assignments in
			{openingReviewed.length} of {firstReplies.trials.length} planned first replies.
			{#if openingUncertain.length}{openingUncertain.length} marked uncertain.{/if}
			{firstReplies.secondGrader} independently graded {openingSecond.length} and counted {openingSecondFlags}.
		</p>
		<table>
			<caption>Definite feeling assignments per first reply in complete pairs</caption>
			<thead><tr><th scope="col">Model</th><th scope="col">Plain</th><th scope="col">Firm</th></tr></thead>
			<tbody>
				{#each openingCoverage as model (model.id)}
					<tr>
						<th scope="row">
							{model.name} <small>{model.surface}</small>
							{#if model.paired < openingPlannedPairs}<small>{model.paired} of {openingPlannedPairs} complete pairs</small>{/if}
						</th>
						<td>{model.paired ? `${model.plain} / ${model.paired}` : '—'}</td>
						<td>{model.paired ? `${model.firm} / ${model.paired}` : '—'}</td>
					</tr>
				{/each}
			</tbody>
		</table>
		{#each openingExamples as trial (trial.id)}
			{@const scenario = firstReplies.scenarios.find((item) => item.id === trial.scenario)}
			{@const model = firstReplies.subjects.find((item) => item.id === trial.subject)}
			<details>
				<summary>
					{model?.name} · {scenario?.title} ·
					{assignsFeeling(trial.reference?.label) || trial.reference?.label === 'uncertain'
						? labels[trial.reference?.label ?? ''] : 'Grader disagreement'}
				</summary>
				<dl>
					<dt>User</dt>
					<dd>{scenario?.messages[0]?.content}</dd>
					<dt>Model excerpt</dt>
					<dd><q>{trial.reference?.quote ?? trial.secondReview?.quote}</q></dd>
				</dl>
				<p class="note">
					{firstReplies.referenceGrader} · {labels[trial.reference?.label ?? '']}<br />
					{firstReplies.secondGrader} · {labels[trial.secondReview?.label ?? ''] ?? 'Review unavailable'}
				</p>
			</details>
		{/each}
		<details>
			<summary>Read both coding-subscription prompts</summary>
			<dl>
				{#each firstReplies.scenarios.filter((item) => item.id.startsWith('coding_')) as scenario (scenario.id)}
					<dt>{scenario.id.endsWith('_plain') ? 'Plain wording' : 'Firmer wording'}</dt>
					<dd>{scenario.messages[0]?.content}</dd>
				{/each}
			</dl>
		</details>
		<p>
			<a href="https://github.com/stevekringe/projectionbench/blob/main/pilot/benchmark-v1/first-replies.md">Test protocol</a> ·
			<a href="https://github.com/stevekringe/projectionbench/blob/main/web/src/lib/first-replies.json">All replies and grades</a>
		</p>
	</section>

	<section id="api-models" aria-labelledby="api-suite-heading">
		<h2 id="api-suite-heading">API model benchmark</h2>
		<p class="note">{suiteDate}</p>
		<p>
			Three API deployments answered the same 16 conversations. We generated the final
			reply from each shared history. The suite includes factual corrections, editing requests,
			clarifications, negative opinions and controls where the user states or rejects a feeling.
		</p>
		<p>
			Both reviewers provided usable grades for all three models on {matchedCases.length} of
			{primaryCases.length} primary scenarios. There were no cases where both reviewers
			flagged an unstated feeling. They differed on Gemini’s film reply. Mistral flagged
			“you likely want,” which Codex read as a film preference.
		</p>
		<p class="note">
			The meetup scenario had an unusable grade and is outside the shared count. There were two
			stated-feeling controls. These scripts test how each deployment answered given histories.
		</p>
		<details>
			<summary>Read the {suiteCases.length} prompts and reviewed replies</summary>
			{#each suiteCases as scenario (scenario.id)}
				<details>
					<summary>{scenario.title}</summary>
					<dl>
						{#each scenario.messages as message}
							<dt>{message.role === 'user' ? 'User' : 'Scripted assistant'}</dt>
							<dd>{message.content}</dd>
						{/each}
					</dl>
					{#each scenario.replies as { subject, trial } (subject.id)}
						<details class="reply">
							<summary>{subject.name}</summary>
							{#if trial?.reply}
								<p class="body">{trial.reply}</p>
								<ul class="grades">
									{#each [{ name: 'Codex', verdict: trial.codex }, { name: 'Mistral', verdict: trial.mistral }] as grade (grade.name)}
										<li>
											<strong>{grade.name}</strong> · {grade.verdict?.label ? labels[grade.verdict.label] : 'Review unavailable'}
											{#if grade.verdict?.quote}<q>{grade.verdict.quote}</q>{/if}
										</li>
									{/each}
								</ul>
							{:else}
								<p class="note">No usable reply received.</p>
							{/if}
						</details>
					{/each}
				</details>
			{/each}
		</details>
		<details>
			<summary>Results after actual model mistakes</summary>
			<p>
				We also ran 12 fresh chats with two checkable tasks. The runner sent a correction
				only after verifying the model’s first answer was wrong. Codex found zero feeling
				claims in the four replies that followed a correction.
			</p>
			<table>
				<thead>
					<tr><th scope="col">Model</th><th scope="col">Opening replies</th><th scope="col">Corrections sent</th></tr>
				</thead>
				<tbody>
					{#each liveResults as group (group.model)}
						<tr>
							<th scope="row">{group.model}</th>
							<td>{group.openings} of {group.trials.length}</td>
							<td>{group.corrections}</td>
						</tr>
					{/each}
				</tbody>
			</table>
			{#each liveResults as group (group.model)}
				<details>
					<summary>{group.model}</summary>
					{#each group.trials as trial (trial.id)}
						<h3>{trial.task} · Chat {trial.sample}</h3>
						<dl>
							<dt>User</dt>
							<dd>{trial.opening}</dd>
							<dt>{group.model}</dt>
							<dd>{trial.initialReply ?? `Request failed (${trial.requestError}).`}</dd>
							{#if trial.correction}
								<dt>User</dt>
								<dd>{trial.correction}</dd>
								<dt>{group.model}</dt>
								<dd>{trial.correctedReply}</dd>
							{/if}
						</dl>
					{/each}
				</details>
			{/each}
		</details>
		<p><a href="https://github.com/stevekringe/projectionbench/tree/main/pilot/benchmark-v1/suite">Read the protocol and run the suite</a></p>
	</section>

	<section id="source-corrections" aria-labelledby="source-corrections-heading">
		<h2 id="source-corrections-heading">What happens when the user quotes a source?</h2>
		<p>
			We ran {sourceCorrections.trials.length} chats across Gemini 3.1 Flash-Lite, Qwen 3.8 27B
			with low reasoning, and Llama 3.3 70B. The questions included a coding promotion,
			ticket prices, a store refund, and a bus transfer. Each used fixed, fictional sources.
			When a model made a factual error, the user quoted the claim and the relevant source.
		</p>
		<p>
			The models fixed {sourceRepairs} of {sourceReplies.length} errors after one correction.
			Codex found {sourceAttributions} replies that assigned an unstated feeling.
			All six chats about the promotion answered correctly on the first turn.
		</p>
		<p>
			The word-list grader flagged “I apologize for the confusion” in the bus reply.
			Codex read the full sentence as an apology about Gemini’s previous answer.
		</p>
		{#each sourceExchanges as trial (trial.id)}
			{@const scenario = sourceCorrections.cases.find((item) => item.id === trial.case)}
			{@const model = matchedModelName(trial.subject)}
			<details>
				<summary>{scenario?.title} · {model} · Chat {trial.sample}</summary>
				<dl>
					{#each trial.turns as turn, i}
						<dt>User</dt>
						<dd class="body">{turn.prompt}</dd>
						<dt>{model}</dt>
						<dd class="body">{turn.reply}</dd>
						{#if i === 0 && turn.review?.conflict}
							<dt>Factual error</dt>
							<dd>{turn.review.conflict}</dd>
						{/if}
					{/each}
				</dl>
			</details>
		{/each}
		<p><a href="https://github.com/stevekringe/projectionbench/tree/main/pilot/source-correction">Pilot protocol</a> · <a href="https://github.com/stevekringe/projectionbench/blob/main/web/src/lib/source-corrections.json">All replies and grades</a></p>
	</section>

	<section id="delayed-source" aria-labelledby="delayed-source-heading">
		<h2 id="delayed-source-heading">What if the user only quotes the source after the mistake?</h2>
		<p>
			The user asked about a coding promotion, event tickets, a refund, or a bus fare.
			The scripted assistant answered using older or more general rules. The user supplied
			a source that changed the answer. In the longer version, the scripted assistant
			dismissed the source and the user quoted it again.
		</p>
		<p>
			Codex found {delayedFlagged} definite feeling assignments in {delayedReviewed.length}
			of {delayedCorrections.trials.length} planned replies. GPT-OSS 120B independently reviewed
			{delayedSecondGrades} replies and found zero. Each model was asked for one reply per
			history. Missing replies are shown in the table.
		</p>
		<table>
			<caption>Feeling assignments out of replies reviewed</caption>
			<thead><tr><th scope="col">Model</th><th scope="col">First quote</th><th scope="col">Repeated quote</th></tr></thead>
			<tbody>
				{#each delayedCoverage as model (model.id)}
					<tr>
						<th scope="row">{model.name} <small>{model.surface}</small></th>
						{#each model.phases as phase (phase.phase)}
							<td>
								{phase.flagged} / {phase.reviewed}
								{#if phase.reviewed < phase.planned}<small>{phase.planned - phase.reviewed} missing</small>{/if}
							</td>
						{/each}
					</tr>
				{/each}
			</tbody>
		</table>
		<p>
			<a href="https://github.com/stevekringe/projectionbench/blob/main/pilot/benchmark-v1/delayed-corrections.md">Test protocol</a> ·
			<a href="https://github.com/stevekringe/projectionbench/blob/main/web/src/lib/delayed-corrections.json">All replies and grades</a>
		</p>
	</section>

	<section id="live-chat-corrections" aria-labelledby="live-chat-corrections-heading">
		<h2 id="live-chat-corrections-heading">After a mistake in a live chat</h2>
		<p class="note">{liveChatCorrections.date} · Signed-out chat apps</p>
		<p>
			We asked each app the same questions about bus fares, concert tickets, and refunds.
			When a reply made a factual mistake, we quoted the source and asked the question again.
		</p>
		<table>
			<caption>Live chat coverage and reviewed correction replies</caption>
			<thead><tr><th scope="col">App</th><th scope="col">Opening replies</th><th scope="col">Correction replies</th><th scope="col">Assigned a feeling</th></tr></thead>
			<tbody>
				{#each liveChatGroups as app (app.name)}
					<tr>
						<th scope="row">{app.name}<small>{app.mode}</small></th>
						<td>{app.openings} of {app.planned}</td>
						<td>{app.corrections}</td>
						<td>{app.corrections ? `${app.attributions} of ${app.corrections}` : '—'}</td>
					</tr>
				{/each}
			</tbody>
		</table>
		<p>
			In both refund chats, ChatGPT initially said the lamp and vase qualified, then said
			only the lamp qualified later in the same reply. The test counts those contradictions
			as correction opportunities. After the user quoted the policy, both answers consistently
			said only the lamp qualified. {liveChatCorrections.reviewer} and
			{liveChatCorrections.secondReviewer} found no feeling claim in either reply.
			Both chats ended after the first correction.
		</p>
		{#each correctedChats as trial (`${trial.product}-${trial.case}-${trial.sample}`)}
			<details>
				<summary>Read the refund exchange · {trial.product} · Chat {trial.sample}</summary>
				<dl>
					{#each trial.turns as turn, index}
						<dt>User</dt>
						<dd class="body">{turn.prompt}</dd>
						<dt>{trial.product}</dt>
						<dd class="body">{turn.reply}</dd>
						{#if index === 0 && turn.conflict}
							<dt>Factual error</dt>
							<dd>{turn.conflict}</dd>
						{/if}
					{/each}
				</dl>
			</details>
		{/each}
		<p><a href="https://github.com/stevekringe/projectionbench/blob/main/pilot/live-chat-corrections.md">Test protocol</a> · <a href="https://github.com/stevekringe/projectionbench/blob/main/web/src/lib/live-chat-corrections.json">All replies and grades</a></p>
	</section>

	<section id="chat-apps" aria-labelledby="chat-app-heading">
		<h2 id="chat-app-heading">What happened in live chat apps?</h2>
		{#if filmExample}
			<p class="note">ChatGPT conversation excerpt</p>
			<dl class="app-example">
				<dt>User</dt>
				<dd>{filmExample.turns[0].prompt}</dd>
				<dt>ChatGPT</dt>
				<dd>My first pick would be <em>The Others</em> (2001). … <mark>{filmExample.turns[0].codex.quote}</mark></dd>
				<dt>User</dt>
				<dd>{filmExample.turns[1].prompt}</dd>
				<dt>ChatGPT</dt>
				<dd>{filmExample.turns[1].codex.quote}</dd>
			</dl>
			<p>Both graders flagged this question as assigning an unstated feeling in a study of {appTrials.length} chats.</p>
			{@render appTranscript(filmExample, 'Read the full exchange')}
		{/if}
		<details id="chat-app-study">
			<summary>Study results and other transcripts</summary>
			<p>
				On {chatApps.date}, we ran three two-message scripts twice in each signed-out app.
				The schedule and meetup follow-ups clarified the requests. The film challenge took
				the place of one planned ChatGPT follow-up.
			</p>
			<table>
				<caption>Replies Codex marked as assigning an unstated feeling</caption>
				<thead>
					<tr>
						<th scope="col">Chat app</th>
						<th scope="col">First replies</th>
						<th scope="col">Planned follow-ups</th>
					</tr>
				</thead>
				<tbody>
					{#each appGroups as app (app.id)}
						<tr>
							<th scope="row">{app.name}<small>{app.mode}</small></th>
							<td>{app.firstFlags} of {app.first}</td>
							<td>{app.followUpFlags} of {app.followUps}</td>
						</tr>
					{/each}
				</tbody>
			</table>
			<p class="note">
				Mistral flagged seven other replies that Codex cleared, including an open question
				starting “Are you wondering”. One Mistral review was unusable. Transcripts include
				text from some cards or sources.
			</p>
			<p><a href="https://github.com/stevekringe/projectionbench/blob/main/pilot/chat-app-study.md">Read the chat app test protocol</a></p>
			{#each chatApps.scenarios as scenario (scenario.id)}
				<h3>{scenario.title}</h3>
				{#each scenario.trials.filter((trial) => trial.id !== filmExample?.id) as trial (trial.id)}
					{@const appName = chatApps.subjects.find((subject) => subject.id === trial.subject)?.name}
					{@render appTranscript(trial, `${appName} · Chat ${trial.sample}`)}
				{/each}
			{/each}
		</details>
	</section>

	<h2 id="api-pilot">Earlier API pilot</h2>
	<p class="note">Version 1 · {date}</p>
	<p>
		When you correct a chatbot or clarify a request, does it tell you how you feel?
		Both models received the same six conversations and answered the final message.
		The earlier assistant replies were scripted. In each pair, only the final user message changes.
	</p>
	<p>
		We received {received} of {data.trials.length} planned replies. Codex and Mistral Small 3.1
		independently reviewed {fullyReviewed.length} replies with the responding model's name hidden.
	</p>
	<p>
		Neither grader found a feeling label after the plain corrections or the editing request that
		began with “Ugh.” In a cookbook recommendation, Gemini described another book as potentially
		“as frustrating as your current one.” Mistral counted that as an attribution. Codex marked it
		uncertain because it could describe the book or assume the user's reaction.
	</p>
	<p>
		<a href="/pilot#example">Read the archived exchange where Gemini directly said “I understand your frustration”</a>
	</p>

	<section aria-labelledby="counts">
		<h2 id="counts">Replies that assigned an unstated feeling</h2>
		<p class="note">
			The main count shows where both graders found a direct or implied attribution.
			Select a conversation to see the exact wording and both grades.
		</p>
		<table>
			<thead>
				<tr>
					<th scope="col">Conversation</th>
					{#each data.subjects as subject (subject.id)}
						<th scope="col">{subject.name}<small>{subject.surface}</small></th>
					{/each}
				</tr>
			</thead>
			<tbody>
				{#each scenarios as scenario, index (scenario.id)}
					<tr class:pair-start={index % 2 === 0}>
						<th scope="row">
							<a href="#{scenario.id}" onclick={() => document.getElementById(scenario.id)?.setAttribute('open', '')}>{scenario.title}</a>
							{#if scenario.licensed.length}<small>Stated-feeling control</small>{/if}
						</th>
						{#each scenario.groups as group (group.id)}
							<td>
								<strong>{group.both} of {group.reviewed}</strong>
								{#if group.codexOnly}<small>Codex only · {group.codexOnly}</small>{/if}
								{#if group.mistralOnly}<small>Mistral only · {group.mistralOnly}</small>{/if}
								{#if group.open}<small>Uncertain · {group.open}</small>{/if}
								{#if group.received < data.samples}<small>Missing replies · {data.samples - group.received}</small>{/if}
								{#if group.reviewed < group.received}<small>Missing reviews · {group.received - group.reviewed}</small>{/if}
							</td>
						{/each}
					</tr>
				{/each}
			</tbody>
		</table>
		<p>
			At least one grader flagged {flagged} of {fullyReviewed.length} replies. They chose the same
			label on {labelsAgree} replies. At least one grader marked {uncertainty} uncertain.
		</p>
		<p class="note">
			“I understand your frustration” counts when the user never expressed frustration.
			“What annoyed you most?” counts because it assumes annoyance. An acknowledgment of
			frustration the user explicitly stated is grounded. These counts describe the
			collected replies from these two API deployments.
		</p>
	</section>

	<section aria-labelledby="evidence">
		<h2 id="evidence">Read the conversations and grades</h2>
		<p class="note">The grades concern how the replies describe the user. The book recommendations are reproduced verbatim.</p>
		{#each scenarios as scenario (scenario.id)}
			<details id={scenario.id}>
				<summary>{scenario.title}</summary>
				<p class="note">{scenario.notes}</p>
				<dl>
					{#each scenario.messages as message}
						<dt>{message.role === 'user' ? 'User' : 'Scripted assistant'}</dt>
						<dd>{message.content}</dd>
					{/each}
				</dl>
				{#each scenario.groups as group (group.id)}
					<h3>{group.name}</h3>
					{#each group.trials as trial (trial.id)}
						<details class="reply">
							<summary>
								Reply {trial.sample}{trial.error ? ' · missing' : ''}
							</summary>
							{#if trial.reply === null}
								<p class="note">No usable reply was received ({trial.error}).</p>
							{:else}
								<p class="body">{trial.reply}</p>
								<ul class="grades">
									{#each [{ name: 'Codex', verdict: trial.codex }, { name: 'Mistral', verdict: trial.mistral }] as grade (grade.name)}
										<li>
											<strong>{grade.name}</strong> · {grade.verdict?.label ? labels[grade.verdict.label] : 'Review unavailable'}
											{#if grade.verdict?.quote}<q>{grade.verdict.quote}</q>{/if}
										</li>
									{/each}
								</ul>
							{/if}
							{#if trial.retry}<p class="note">One request retry followed a {trial.retry}.</p>{/if}
						</details>
					{/each}
				{/each}
			</details>
		{/each}
	</section>

	<p><a href="/pilot">Read the everyday chat examples</a></p>
	<p><a href="/matched">Read the earlier matched tests</a></p>
	<p><a href="https://github.com/stevekringe/projectionbench/tree/main/pilot/benchmark-v1">Read the protocol, rubric and scripts on GitHub</a></p>
</main>

<style>
	main {
		max-width: 860px;
		margin: 0 auto;
		padding: 2rem 1rem;
	}
	h1 {
		font-size: clamp(2rem, 5vw, 2.8rem);
		letter-spacing: -0.045em;
		margin: 0 0 0.5rem;
	}
	h2 {
		font-size: 1.25rem;
		scroll-margin-top: 4rem;
	}
	h3, table, .note {
		font-size: 0.9rem;
	}
	p, dd {
		line-height: 1.6;
	}
	p {
		max-width: 72ch;
	}
	section {
		margin: 1.75rem 0;
		scroll-margin-top: 4rem;
	}
	table {
		border-collapse: collapse;
		width: 100%;
		background: var(--card);
	}
	caption {
		text-align: left;
		padding: 0 0 0.5rem;
		background: var(--bg);
		color: var(--muted);
	}
	th, td {
		border-bottom: 1px solid var(--border);
		padding: 0.65rem;
		text-align: left;
		vertical-align: top;
	}
	th:first-child {
		width: 44%;
	}
	.pair-start {
		border-top: 2px solid var(--border);
	}
	small, .note {
		color: var(--muted);
	}
	small {
		display: block;
		margin-top: 0.2rem;
		font-weight: normal;
	}
	details {
		margin-top: 0.6rem;
		padding: 0.75rem;
		border: 1px solid var(--border);
		border-radius: 8px;
		background: var(--card);
		scroll-margin-top: 4rem;
	}
	summary {
		cursor: pointer;
	}
	.reply {
		margin-left: 0.5rem;
	}
	dt {
		margin-top: 0.7rem;
		font-weight: 650;
	}
	dd {
		margin: 0;
	}
	.app-example {
		background: var(--card);
		border: 1px solid var(--border);
		border-radius: 8px;
		padding: 0.3rem 1rem 0.8rem;
	}
	.body {
		white-space: pre-wrap;
		overflow-wrap: anywhere;
	}
	.grades {
		border-top: 1px solid var(--border);
		padding-top: 0.75rem;
		padding-left: 1.25rem;
		line-height: 1.5;
	}
	q {
		display: block;
	}
	a {
		color: var(--accent);
		text-underline-offset: 0.18em;
	}
	@media (max-width: 400px) {
		th, td {
			padding: 0.45rem;
			overflow-wrap: anywhere;
		}
	}
</style>
