document.addEventListener("DOMContentLoaded", () => {
  const activitiesList = document.getElementById("activities-list");
  const activitySelect = document.getElementById("activity");
  const signupForm = document.getElementById("signup-form");
  const messageDiv = document.getElementById("message");

  function clearActivitySelect() {
    activitySelect.innerHTML = '<option value="">-- 활동을 선택하세요 --</option>';
  }

  async function unregisterParticipant(activityName, email) {
    const response = await fetch(
      `/activities/${encodeURIComponent(activityName)}/participants?email=${encodeURIComponent(email)}`,
      {
        method: "DELETE",
        cache: "no-store",
      }
    );

    const result = await response.json();

    if (!response.ok) {
      throw new Error(result.detail || "Failed to unregister participant");
    }

    return result;
  }

  function createParticipantList(activityName, participants = []) {
    const participantsSection = document.createElement("div");
    participantsSection.className = "participants-section";

    const heading = document.createElement("p");
    heading.className = "participants-heading";
    heading.textContent = "Participants";
    participantsSection.appendChild(heading);

    if (participants.length === 0) {
      const emptyState = document.createElement("p");
      emptyState.className = "participants-empty";
      emptyState.textContent = "No one has signed up yet.";
      participantsSection.appendChild(emptyState);
      return participantsSection;
    }

    const list = document.createElement("ul");
    list.className = "participants-list";

    participants.forEach((participant) => {
      const item = document.createElement("li");
      const participantName = document.createElement("span");
      participantName.textContent = participant;

      const removeButton = document.createElement("button");
      removeButton.type = "button";
      removeButton.className = "participant-remove-button";
      removeButton.setAttribute("aria-label", `Unregister ${participant} from ${activityName}`);
      removeButton.title = "Unregister participant";
      removeButton.innerHTML = "&times;";
      removeButton.addEventListener("click", async () => {
        try {
          const result = await unregisterParticipant(activityName, participant);
          messageDiv.textContent = result.message;
          messageDiv.className = "success";
          messageDiv.classList.remove("hidden");
          await fetchActivities();
          setTimeout(() => {
            messageDiv.classList.add("hidden");
          }, 5000);
        } catch (error) {
          messageDiv.textContent = error.message || "Failed to unregister participant";
          messageDiv.className = "error";
          messageDiv.classList.remove("hidden");
          console.error("Error unregistering participant:", error);
        }
      });

      item.appendChild(participantName);
      item.appendChild(removeButton);
      list.appendChild(item);
    });

    participantsSection.appendChild(list);
    return participantsSection;
  }

  function renderActivities(activities) {
    activitiesList.innerHTML = "";
    clearActivitySelect();

    Object.entries(activities).forEach(([name, details]) => {
      const activityCard = document.createElement("article");
      activityCard.className = "activity-card";

      const cardHeader = document.createElement("div");
      cardHeader.className = "activity-card-header";

      const title = document.createElement("h4");
      title.textContent = name;

      const spotsLeft = details.max_participants - details.participants.length;
      const badge = document.createElement("span");
      badge.className = spotsLeft > 0 ? "availability-badge" : "availability-badge full";
      badge.textContent = spotsLeft > 0 ? `${spotsLeft} spots left` : "Full";

      cardHeader.appendChild(title);
      cardHeader.appendChild(badge);

      const description = document.createElement("p");
      description.textContent = details.description;

      const schedule = document.createElement("p");
      schedule.innerHTML = `<strong>Schedule:</strong> ${details.schedule}`;

      const capacity = document.createElement("p");
      capacity.innerHTML = `<strong>Capacity:</strong> ${details.participants.length} / ${details.max_participants}`;

      const remainingSpots = document.createElement("p");
      remainingSpots.innerHTML = `<strong>Remaining spots:</strong> ${spotsLeft}`;

      activityCard.appendChild(cardHeader);
      activityCard.appendChild(description);
      activityCard.appendChild(schedule);
      activityCard.appendChild(capacity);
      activityCard.appendChild(remainingSpots);
      activityCard.appendChild(createParticipantList(name, details.participants));

      activitiesList.appendChild(activityCard);

      const option = document.createElement("option");
      option.value = name;
      option.textContent = name;
      activitySelect.appendChild(option);
    });
  }

  // API에서 활동 목록을 가져오는 함수
  async function fetchActivities() {
    try {
      const response = await fetch("/activities", {
        cache: "no-store",
      });
      const activities = await response.json();

      // 로딩 메시지 제거
      renderActivities(activities);
    } catch (error) {
      activitiesList.innerHTML = "<p>활동 목록을 불러오지 못했습니다. 잠시 후 다시 시도해 주세요.</p>";
      console.error("Error fetching activities:", error);
    }
  }

  // 신청 폼 제출 처리
  signupForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const email = document.getElementById("email").value;
    const activity = document.getElementById("activity").value;

    try {
      const response = await fetch(
        `/activities/${encodeURIComponent(activity)}/signup?email=${encodeURIComponent(email)}`,
        {
          method: "POST",
          cache: "no-store",
        }
      );

      const result = await response.json();

      if (response.ok) {
        messageDiv.textContent = result.message;
        messageDiv.className = "success";
        signupForm.reset();
        await fetchActivities();
      } else {
        messageDiv.textContent = result.detail || "오류가 발생했습니다";
        messageDiv.className = "error";
      }

      messageDiv.classList.remove("hidden");

      // 5초 후 메시지 숨김
      setTimeout(() => {
        messageDiv.classList.add("hidden");
      }, 5000);
    } catch (error) {
      messageDiv.textContent = "신청에 실패했습니다. 다시 시도해 주세요.";
      messageDiv.className = "error";
      messageDiv.classList.remove("hidden");
      console.error("Error signing up:", error);
    }
  });

  // 앱 초기화
  fetchActivities();
});
